#!/usr/bin/env python3.13
"""Check every page for the site's SEO, accessibility and CSP rules.

    python3.13 tools/validate_seo.py            check everything, exit 1 on any error
    python3.13 tools/validate_seo.py -q         print only errors and the summary
    python3.13 tools/validate_seo.py PAGE...    page checks for these pages only
                                                (site-wide checks still run)

Pages are the same set tools/stamp.py stamps. For every page:

- exactly one <h1>, and no skipped heading level inside <main> (h2 -> h4)
- indexable pages: <title> 50-60 characters, meta description 140-160
  (noindex pages: reported as warnings only)
- <link rel="canonical"> absolute, https://www.consumeit.in/..., matching the
  file's own path; og:url equals it (a noindex page may omit both: warning)
- og:title/description/url/image/image:alt, twitter:card/title/description/
  image/image:alt present and non-empty; og:image and twitter:image are
  absolute https://www.consumeit.in/ URLs that resolve to a file; when
  tools/make_og.py made the page its own image (assets/img/og/manifest.json),
  og:image and twitter:image must point at it
- every site image named in JSON-LD (image, logo, primaryImageOfPage,
  thumbnailUrl, contentUrl) resolves to a file
- every <script type="application/ld+json"> parses; every FAQPage question
  and answer appears in the page's visible text (whitespace and tags ignored)
- no inline <script> other than JSON-LD, no on*= event-handler attributes
- every <img> has a non-empty alt, width and height
- every internal href/src resolves to a file, and every #fragment to an id on
  the target page; no duplicate ids; titles unique across the site

Site-wide: sitemap.xml lists exactly the indexable canonicals and each <loc>
resolves to a file; robots.txt has a Sitemap: line pointing at that sitemap;
every https://www.consumeit.in link in llms.txt resolves; every target in the
search index in assets/js/search.js resolves.

Uses only the standard library.
"""
from __future__ import annotations

import html
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import stamp  # noqa: E402

ROOT = stamp.ROOT
ORIGIN = "https://www.consumeit.in"
TITLE_RANGE = (50, 60)
DESC_RANGE = (140, 160)
REQUIRED_META = [
    ("property", "og:title"), ("property", "og:description"), ("property", "og:url"),
    ("property", "og:image"), ("property", "og:image:alt"),
    ("name", "twitter:card"), ("name", "twitter:title"), ("name", "twitter:description"),
    ("name", "twitter:image"), ("name", "twitter:image:alt"),
]
BLOCK = {
    "p", "div", "li", "ul", "ol", "dl", "dt", "dd", "br", "hr", "section", "article",
    "aside", "header", "footer", "main", "nav", "h1", "h2", "h3", "h4", "h5", "h6",
    "table", "thead", "tbody", "tr", "td", "th", "caption", "figure", "figcaption",
    "blockquote", "details", "summary", "button", "address", "form", "label",
}
HIDDEN_TEXT = {"script", "style", "template", "noscript", "title", "svg"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
        "source", "track", "wbr"}


def norm(text: str) -> str:
    text = html.unescape(text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = (text.replace(" ", " ").replace("’", "'").replace("‘", "'")
                .replace("“", '"').replace("”", '"'))
    text = re.sub(r"\s+([,.;:!?)])", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


class Page(HTMLParser):
    """Collects everything the checks need in one pass."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.in_head = False
        self.main_depth = 0  # >0 while inside <main>
        self.title = None
        self._title_buf = None
        self.meta: dict[tuple[str, str], str] = {}
        self.canonical = []
        self.h1 = 0
        self.main_headings: list[tuple[int, int]] = []  # (level, line)
        self.ids: dict[str, int] = {}
        self.dup_ids: set[str] = set()
        self.links: list[tuple[str, int, str]] = []  # (url, line, attr)
        self.imgs: list[tuple[dict, int]] = []
        self.scripts: list[tuple[dict, int, str]] = []
        self._script = None
        self.handlers: list[tuple[str, str, int]] = []
        self.text: list[str] = []
        self._skip = 0

    # -- parser hooks
    def handle_starttag(self, tag, attrs):
        a = {k: (v if v is not None else "") for k, v in attrs}
        line = self.getpos()[0]
        if tag not in VOID:
            self.stack.append(tag)
        if tag == "head":
            self.in_head = True
        elif tag == "body":
            self.in_head = False
        if tag == "main":
            self.main_depth += 1
        for k in a:
            if k.startswith("on"):
                self.handlers.append((tag, k, line))
        if "id" in a:
            i = a["id"]
            if i in self.ids:
                self.dup_ids.add(i)
            self.ids[i] = line
        if tag == "a" and "name" in a:
            self.ids.setdefault(a["name"], line)
        if tag == "title" and self.in_head and self.title is None:
            self._title_buf = []
        if tag == "meta":
            for kind in ("property", "name"):
                if kind in a:
                    self.meta[(kind, a[kind])] = a.get("content", "")
        if tag == "link":
            rel = a.get("rel", "").lower().split()
            if "canonical" in rel:
                self.canonical.append(a.get("href", ""))
            elif {"stylesheet", "preload", "icon", "apple-touch-icon", "manifest"} & set(rel):
                self.links.append((a.get("href", ""), line, "link href"))
        if tag in ("a", "area") and "href" in a:
            self.links.append((a["href"], line, "href"))
        if tag in ("img", "source", "video", "audio", "iframe", "script") and a.get("src"):
            self.links.append((a["src"], line, f"{tag} src"))
        if tag == "img":
            self.imgs.append((a, line))
        if tag == "script":
            self._script = (a, line, [])
        if re.fullmatch(r"h[1-6]", tag):
            lvl = int(tag[1])
            if lvl == 1:
                self.h1 += 1
            if self.main_depth:
                self.main_headings.append((lvl, line))
        if tag in HIDDEN_TEXT or self.in_head:
            self._skip += 1 if tag in HIDDEN_TEXT and tag not in VOID else 0
        if tag in BLOCK:
            self.text.append(" ")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in self.stack:
            while self.stack:
                t = self.stack.pop()
                if t == tag:
                    break
        if tag == "head":
            self.in_head = False
        if tag == "main" and self.main_depth:
            self.main_depth -= 1
        if tag == "title" and self._title_buf is not None:
            self.title = "".join(self._title_buf)
            self._title_buf = None
        if tag == "script" and self._script:
            a, line, buf = self._script
            self.scripts.append((a, line, "".join(buf)))
            self._script = None
        if tag in HIDDEN_TEXT and self._skip:
            self._skip -= 1
        if tag in BLOCK:
            self.text.append(" ")

    def handle_data(self, data):
        if self._title_buf is not None:
            self._title_buf.append(data)
        if self._script is not None:
            self._script[2].append(data)
            return
        if not self._skip and not self.in_head:
            self.text.append(data)


# --------------------------------------------------------------------------
OG_MANIFEST_FILE = ROOT / "assets/img/og/manifest.json"
try:
    OG_MANIFEST: dict = json.loads(OG_MANIFEST_FILE.read_text(encoding="utf-8"))
except (OSError, ValueError):
    OG_MANIFEST = {}
IMAGE_KEYS = ("image", "logo", "primaryImageOfPage", "thumbnailUrl", "contentUrl")


def ld_images(node) -> list:
    """Every image URL named in a JSON-LD value (strings, ImageObjects, lists)."""
    out = []
    if isinstance(node, list):
        for x in node:
            out += ld_images(x)
    elif isinstance(node, dict):
        is_img = node.get("@type") == "ImageObject"
        for k, v in node.items():
            if k in IMAGE_KEYS or (is_img and k == "url"):
                if isinstance(v, str):
                    out.append(v)
                else:
                    out += ld_images(v)
            elif isinstance(v, (dict, list)):
                out += ld_images(v)
    return out


def page_url(rel: str) -> str:
    if rel == "index.html":
        return ORIGIN + "/"
    return f"{ORIGIN}/{rel}"


def target_file(path: str) -> Path | None:
    """Map a site path to a file. Strict: links must use the real file URL
    (/x.html or /). Extensionless (/about) and folder (/industries/) URLs work
    on Render only through a redirect or rewrite, so they count as broken."""
    path = unquote(path)
    if path in ("", "/"):
        return ROOT / "index.html"
    if path.endswith("/"):
        return None
    p = ROOT / path.lstrip("/")
    return p if p.is_file() else None


class Site:
    def __init__(self):
        self.parsed: dict[Path, Page] = {}

    def parse(self, f: Path) -> Page:
        if f not in self.parsed:
            pg = Page()
            pg.feed(f.read_text(encoding="utf-8"))
            pg.close()
            self.parsed[f] = pg
        return self.parsed[f]

    def check_url(self, raw: str, base: Path) -> str | None:
        """Return an error string if an internal URL does not resolve, else None."""
        raw = html.unescape(raw.strip())
        if not raw or raw.startswith(("mailto:", "tel:", "data:", "sms:")):
            return None
        if raw.startswith("javascript:"):
            return f"javascript: URL {raw!r}"
        parts = urlsplit(raw)
        if parts.scheme in ("http", "https"):
            if parts.netloc not in ("www.consumeit.in", "consumeit.in"):
                return None  # external
        elif parts.scheme or raw.startswith("//"):
            return None
        if not parts.path and not parts.scheme:
            target = base  # "#frag" or "?q" on the same page
        elif parts.path.startswith("/") or parts.scheme:
            target = target_file(parts.path or "/")
        else:
            rel = (base.parent / parts.path).resolve()
            try:
                target = target_file("/" + rel.relative_to(ROOT).as_posix())
            except ValueError:
                target = None
        if target is None:
            return f"broken link {raw!r}"
        frag = unquote(parts.fragment)
        if frag and target.suffix == ".html":
            if frag not in self.parse(target).ids:
                return f"missing #{frag} on {target.relative_to(ROOT).as_posix()} ({raw!r})"
        return None


def faq_items(data) -> list[tuple[str, str]]:
    out = []

    def walk(node):
        if isinstance(node, list):
            for n in node:
                walk(n)
        elif isinstance(node, dict):
            t = node.get("@type")
            types = t if isinstance(t, list) else [t]
            if "FAQPage" in types:
                for q in node.get("mainEntity", []) or []:
                    ans = q.get("acceptedAnswer") or {}
                    if isinstance(ans, list):
                        ans = ans[0] if ans else {}
                    out.append((q.get("name", ""), ans.get("text", "")))
            for v in node.values():
                if isinstance(v, (dict, list)):
                    walk(v)

    walk(data)
    return out


def check_page(site: Site, f: Path, errors: list, warns: list):
    rel = f.relative_to(ROOT).as_posix()
    pg = site.parse(f)
    E = lambda m: errors.append(f"{rel}: {m}")  # noqa: E731
    W = lambda m: warns.append(f"{rel}: {m}")  # noqa: E731
    robots = pg.meta.get(("name", "robots"), "").lower()
    noindex = "noindex" in robots
    soft = W if noindex else E

    # headings
    if pg.h1 != 1:
        E(f"{pg.h1} <h1> elements (need exactly 1)")
    prev = None
    for lvl, line in pg.main_headings:
        if prev is not None and lvl > prev + 1:
            E(f"heading skips a level inside <main>: h{prev} -> h{lvl} (line {line})")
        prev = lvl

    # title, description
    title = norm(pg.title or "")
    desc = norm(pg.meta.get(("name", "description"), ""))
    if not title:
        E("no <title>")
    elif not TITLE_RANGE[0] <= len(title) <= TITLE_RANGE[1]:
        soft(f"title is {len(title)} chars (want {TITLE_RANGE[0]}-{TITLE_RANGE[1]}): {title!r}")
    if not desc:
        soft("no meta description")
    elif not DESC_RANGE[0] <= len(desc) <= DESC_RANGE[1]:
        soft(f"description is {len(desc)} chars (want {DESC_RANGE[0]}-{DESC_RANGE[1]})")

    # canonical + og:url
    want = page_url(rel)
    if len(pg.canonical) > 1:
        E(f"{len(pg.canonical)} canonical links")
    if not pg.canonical:
        soft("no <link rel=\"canonical\">")
    elif pg.canonical[0] != want:
        E(f"canonical {pg.canonical[0]!r} should be {want!r}")
    ogurl = pg.meta.get(("property", "og:url"))
    if ogurl is not None and pg.canonical and ogurl != pg.canonical[0]:
        E(f"og:url {ogurl!r} differs from canonical")

    # social tags
    for kind, key in REQUIRED_META:
        if not pg.meta.get((kind, key), "").strip():
            (W if noindex and key == "og:url" else E)(f"missing {key}")

    own = OG_MANIFEST.get(pg.canonical[0]) if pg.canonical else None
    for kind, key in (("property", "og:image"), ("name", "twitter:image")):
        img = pg.meta.get((kind, key), "")
        if img and not img.startswith(ORIGIN + "/"):
            E(f"{key} {img!r} is not an absolute {ORIGIN}/ URL")
        elif img and site.check_url(img, f):
            E(f"{key}: {site.check_url(img, f)}")
        elif img and own and not noindex and img != ORIGIN + own:
            E(f"{key} {img!r} should be the page's own image {ORIGIN + own!r} "
              "(run python3.13 tools/make_og.py --apply)")

    # scripts and JSON-LD
    for a, line, body in pg.scripts:
        typ = a.get("type", "").lower()
        if typ == "application/ld+json":
            try:
                data = json.loads(body)
            except json.JSONDecodeError as e:
                E(f"JSON-LD on line {line} does not parse: {e}")
                continue
            for img in ld_images(data):
                if img.startswith(ORIGIN + "/") and site.check_url(img, f):
                    E(f"JSON-LD image on line {line}: {site.check_url(img, f)}")
            visible = norm("".join(pg.text))
            for q, ans in faq_items(data):
                for label, s in (("question", q), ("answer", ans)):
                    n = norm(s)
                    if not n:
                        E(f"FAQPage has an empty {label}")
                    elif n not in visible:
                        E(f"FAQPage {label} not in visible text: {n[:80]!r}")
        elif not a.get("src"):
            E(f"inline <script> on line {line} (only JSON-LD may be inline)")
    for tag, attr, line in pg.handlers:
        E(f"inline event handler {attr}= on <{tag}> (line {line})")

    # images
    for a, line in pg.imgs:
        if not a.get("alt", "").strip():
            E(f"<img src={a.get('src')!r}> on line {line} has no alt text")
        if not a.get("width") or not a.get("height"):
            E(f"<img src={a.get('src')!r}> on line {line} has no width/height")

    # ids and links
    for i in sorted(pg.dup_ids):
        E(f"duplicate id {i!r}")
    for url, line, attr in pg.links:
        err = site.check_url(url, f)
        if err:
            E(f"{attr} line {line}: {err}")
    return title, noindex


def check_site(site: Site, indexable: dict[str, Path], errors: list, warns: list):
    # sitemap
    sm = ROOT / "sitemap.xml"
    if not sm.is_file():
        errors.append("sitemap.xml missing")
        locs = []
    else:
        locs = re.findall(r"<loc>([^<]+)</loc>", sm.read_text(encoding="utf-8"))
    for loc in locs:
        parts = urlsplit(loc)
        if f"{parts.scheme}://{parts.netloc}" != ORIGIN:
            errors.append(f"sitemap.xml: {loc} is not on {ORIGIN}")
        elif target_file(parts.path) is None:
            errors.append(f"sitemap.xml: {loc} does not resolve to a file")
        elif loc not in indexable:
            errors.append(f"sitemap.xml: {loc} is not an indexable page (noindex or wrong canonical)")
    if len(set(locs)) != len(locs):
        errors.append("sitemap.xml: duplicate <loc> entries")
    for url in indexable:
        if url not in locs:
            errors.append(f"sitemap.xml: indexable page {url} missing (run python3 tools/build_sitemap.py)")

    # robots.txt
    rb = ROOT / "robots.txt"
    if not rb.is_file():
        errors.append("robots.txt missing")
    else:
        lines = re.findall(r"(?im)^\s*sitemap:\s*(\S+)", rb.read_text(encoding="utf-8"))
        if f"{ORIGIN}/sitemap.xml" not in lines:
            errors.append(f"robots.txt: no 'Sitemap: {ORIGIN}/sitemap.xml' line")

    # llms.txt
    lt = ROOT / "llms.txt"
    if not lt.is_file():
        errors.append("llms.txt missing")
    else:
        for url in re.findall(r"\]\((https?://[^)\s]+)\)", lt.read_text(encoding="utf-8")):
            if urlsplit(url).netloc.endswith("consumeit.in"):
                err = site.check_url(url, ROOT / "index.html")
                if err:
                    errors.append(f"llms.txt: {err}")

    # search.js index (same URL rules as the parser in that file)
    sj = ROOT / "assets/js/search.js"
    if sj.is_file():
        src = sj.read_text(encoding="utf-8")
        m = re.search(r"const DATA = \[(.*?)\n\];", src, re.S)
        rows = re.findall(r"^'((?:[^'\\]|\\.)*)',?$", m.group(1), re.M) if m else []
        if not rows:
            errors.append("assets/js/search.js: could not read the DATA array")
        for row in rows:
            p = row.split("|")
            if len(p) < 5:
                errors.append(f"assets/js/search.js: malformed row {row[:60]!r}")
                continue
            u = re.sub(r"^l/", "locations/", re.sub(r"^s/", "services/", p[0]))
            u = "/" + re.sub(r"^([^#]*[a-z])(#|$)", r"\1.html\2", u)
            err = site.check_url(u, ROOT / "index.html")
            if err:
                errors.append(f"assets/js/search.js: row {p[1]!r}: {err}")
        pop = re.search(r"const POP = \[([\d,\s]+)\]", src)
        if pop and rows:
            for i in (int(x) for x in pop.group(1).split(",") if x.strip()):
                if i >= len(rows):
                    errors.append(f"assets/js/search.js: POP index {i} is past the end of DATA")

    # contact.html?industry=<slug> is only filled in for slugs site.js knows
    js = (ROOT / "assets/js/site.js").read_text(encoding="utf-8")
    known = set(re.findall(r"'([a-z0-9-]+)': '", js.split("var INDUSTRIES = {", 1)[-1].split("};", 1)[0]))
    for f in sorted((ROOT / "_data/industries").glob("*.json")):
        if f.stem not in known:
            errors.append(f"assets/js/site.js: INDUSTRIES has no label for {f.stem!r}")


def main(argv: list[str]) -> int:
    quiet = "-q" in argv
    only = [a for a in argv if not a.startswith("-")]
    site = Site()
    errors: list[str] = []
    warns: list[str] = []
    pages = list(stamp.pages())
    chosen = [stamp.resolve(a) for a in only] if only else pages
    titles: dict[str, list[str]] = {}
    indexable: dict[str, Path] = {}
    for f in pages:
        pg = site.parse(f)
        if "noindex" not in pg.meta.get(("name", "robots"), "").lower() and pg.canonical:
            indexable[pg.canonical[0]] = f
    for f in chosen:
        title, noindex = check_page(site, f, errors, warns)
        if title and not noindex:
            titles.setdefault(title, []).append(f.relative_to(ROOT).as_posix())
    for t, fs in titles.items():
        if len(fs) > 1:
            errors.append(f"duplicate title {t!r} on {', '.join(fs)}")
    check_site(site, indexable, errors, warns)

    if not quiet:
        for w in warns:
            print("warn: ", w)
    for e in errors:
        print("ERROR:", e)
    print(f"\n{len(chosen)} page(s) checked, {len(indexable)} indexable; "
          f"{len(errors)} error(s), {len(warns)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

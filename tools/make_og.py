#!/usr/bin/env python3
"""Generate a 1200x630 Open Graph image for every indexable page.

    python3.13 tools/make_og.py                 render images for new or changed pages
    python3.13 tools/make_og.py --force         re-render every image
    python3.13 tools/make_og.py --only a.html b/c.html   just these pages
    python3.13 tools/make_og.py --list          print path -> headline, render nothing
    python3.13 tools/make_og.py --check         exit 1 if an image or manifest entry is
                                                missing or out of date (renders nothing)
    python3.13 tools/make_og.py --prune         also delete PNGs no page uses any more
    python3.13 tools/make_og.py --logo          (re)build assets/img/logo/logo-512.png
    python3.13 tools/make_og.py --apply         also point each page's og:image, twitter:image,
                                                image alt text and JSON-LD image at its own PNG
                                                (industry pages get theirs from build_industries.py)

Pages: every page tools/build_sitemap.py would list (stamped, not noindex, with a
canonical), plus any page in sitemap.xml that exists on disk. New pages are
picked up automatically the next time the script runs.

Headline: the page's <h1> if it is 60 characters or fewer; otherwise the H1's
first sentence; otherwise the <title> without the "| Consumeit" suffix;
otherwise the H1 cut at a word boundary. Put a page in OVERRIDES to choose the
text yourself.

Output: assets/img/og/<slug>.png, where the slug is the page path without
".html" and with "/" turned into "-" (services/seo.html -> services-seo.png,
index.html -> index.png), and assets/img/og/manifest.json, which maps each
page's canonical URL to its image path ("/assets/img/og/services-seo.png").

Re-running is cheap: each PNG carries a tEXt chunk with a hash of its headline,
label and template, so unchanged pages are skipped.

Renderer: headless Google Chrome or Chromium (set CHROME=/path/to/binary to
pick one). Fonts (Inter) and the logo are inlined as data: URIs, so the render
needs no server and no network.
"""
from __future__ import annotations

import argparse
import base64
import concurrent.futures as cf
import hashlib
import html
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

sys.dont_write_bytecode = True  # keep tools/ free of __pycache__
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_sitemap  # noqa: E402
import stamp  # noqa: E402

ROOT = stamp.ROOT
ORIGIN = "https://www.consumeit.in"
OUT = ROOT / "assets/img/og"
MANIFEST = OUT / "manifest.json"
LOGO_SVG = ROOT / "assets/img/logo/black-logo.svg"
LOGO_512 = ROOT / "assets/img/logo/logo-512.png"
FONT = ROOT / "assets/fonts/Inter-normal.woff2"
W, H = 1200, 630
MAX_HEADLINE = 60
MAX_BYTES = 150 * 1024
TEMPLATE_VERSION = "1"  # bump to force every image to re-render after a design change

# Page path (relative to the site root) -> headline, when the automatic choice
# reads badly. Keep each one at 60 characters or fewer.
OVERRIDES: dict[str, str] = {
    "privacy.html": "Privacy Policy",  # keep the short legal headline; the H1 adds "for consumeit.in"
}

# Small label shown above the headline. Folder pages use FOLDER_LABELS.
PAGE_LABELS = {
    "index.html": "Digital marketing agency",
    "service.html": "Services",
    "industries.html": "Industries",
    "blog.html": "Blog",
    "free-tools.html": "Free tools",
    "glossary.html": "Glossary",
    "how-we-work.html": "How we work",
    "about.html": "About",
    "contact.html": "Contact",
    "pricing.html": "Pricing",
    "faq.html": "FAQ",
    "privacy.html": "Legal",
    "terms.html": "Legal",
    "content-creation.html": "Live course",
}
FOLDER_LABELS = {
    "services": "Service",
    "industries": "Industry",
    "blog": "Blog",
    "free-tools": "Free tool",
    "locations": "Location",
}

H1 = re.compile(r"<h1\b[^>]*>(.*?)</h1>", re.S | re.I)
TITLE = re.compile(r"<title>(.*?)</title>", re.S | re.I)
TAG = re.compile(r"<[^>]+>")
LOC = re.compile(r"<loc>([^<]+)</loc>")
CANON = re.compile(r'<link\s+rel="canonical"\s+href="([^"]+)"', re.I)
ROBOTS = re.compile(r'<meta\s+name="robots"\s+content="([^"]*)"', re.I)


# --------------------------------------------------------------------------
# Pages and headlines
# --------------------------------------------------------------------------

def clean(fragment: str) -> str:
    text = html.unescape(TAG.sub(" ", fragment))
    text = re.sub(r"\s+", " ", text).strip()
    return re.sub(r"\s+([,.;:!?])", r"\1", text)  # "Consumeit , a" -> "Consumeit, a"


def cut(text: str, limit: int = MAX_HEADLINE) -> str:
    if len(text) <= limit:
        return text
    head = text[: limit - 1].rsplit(" ", 1)[0].rstrip(" ,;:-")
    return head + "…"


def headline(rel: str, text: str) -> str:
    if rel in OVERRIDES:
        return OVERRIDES[rel]
    m = H1.search(text)
    h1 = clean(m.group(1)) if m else ""
    if h1 and len(h1) <= MAX_HEADLINE:
        return h1
    first = re.split(r"(?<=[.!?])\s+", h1, maxsplit=1)[0] if h1 else ""
    if first and first != h1 and 15 <= len(first) <= MAX_HEADLINE:
        return first
    t = TITLE.search(text)
    title = clean(t.group(1)) if t else ""
    title = re.sub(r"\s*\|\s*Consumeit\s*$", "", title)
    if title and len(title) <= MAX_HEADLINE:
        return title
    return cut(h1 or title or "Consumeit")


def label(rel: str) -> str:
    if rel in PAGE_LABELS:
        return PAGE_LABELS[rel]
    parts = rel.split("/")
    if len(parts) > 1:
        return FOLDER_LABELS.get(parts[0], "Consumeit")
    return "Consumeit"


def slug(rel: str) -> str:
    return rel[: -len(".html")].replace("/", "-") if rel.endswith(".html") else rel.replace("/", "-")


def collect_pages() -> list[tuple[str, Path]]:
    """[(canonical_url, path)] for indexable pages + sitemap.xml pages on disk."""
    found = {url: p for url, p in build_sitemap.indexable()}
    sm = ROOT / "sitemap.xml"
    if sm.is_file():
        for url in LOC.findall(sm.read_text(encoding="utf-8")):
            url = url.strip()
            if url in found or not url.startswith(ORIGIN + "/"):
                continue
            path = url[len(ORIGIN):]
            p = ROOT / ("index.html" if path == "/" else path.lstrip("/"))
            if p.is_file():
                found[url] = p
    return sorted(found.items(), key=lambda kv: kv[0])


def page_from_arg(arg: str) -> tuple[str, Path]:
    p = Path(arg)
    p = (p if p.is_absolute() else Path.cwd() / p).resolve()
    if not p.is_file():
        p = (ROOT / arg).resolve()
    if not p.is_file():
        raise SystemExit(f"--only: no such file: {arg}")
    text = p.read_text(encoding="utf-8")
    head = text.split("</head>", 1)[0]
    canon = CANON.search(head)
    if not canon:
        raise SystemExit(f"--only: {arg} has no <link rel=\"canonical\">")
    robots = ROBOTS.search(head)
    if robots and "noindex" in robots.group(1).lower():
        print(f"note: {arg} is noindex; rendering anyway")
    return canon.group(1), p


# --------------------------------------------------------------------------
# PNG helpers (pure Python, no Pillow)
# --------------------------------------------------------------------------

PNG_SIG = b"\x89PNG\r\n\x1a\n"
KEY_NAME = b"consumeit-og"


def png_chunks(data: bytes):
    if not data.startswith(PNG_SIG):
        return
    i = 8
    while i + 8 <= len(data):
        (n,) = struct.unpack(">I", data[i: i + 4])
        typ = data[i + 4: i + 8]
        yield typ, data[i + 8: i + 8 + n], i, i + 12 + n
        i += 12 + n


def png_key(path: Path) -> str | None:
    try:
        data = path.read_bytes()
    except OSError:
        return None
    for typ, body, _, _ in png_chunks(data):
        if typ == b"tEXt" and body.startswith(KEY_NAME + b"\0"):
            return body[len(KEY_NAME) + 1:].decode("latin-1")
        if typ == b"IDAT":
            break
    return None


def png_with_key(data: bytes, key: str) -> bytes:
    """Insert (or replace) our tEXt chunk right after IHDR."""
    out, inserted = bytearray(PNG_SIG), False
    for typ, body, start, end in png_chunks(data):
        if typ == b"tEXt" and body.startswith(KEY_NAME + b"\0"):
            continue
        out += data[start:end]
        if typ == b"IHDR" and not inserted:
            text = KEY_NAME + b"\0" + key.encode("latin-1")
            out += struct.pack(">I", len(text)) + b"tEXt" + text
            out += struct.pack(">I", zlib.crc32(b"tEXt" + text) & 0xFFFFFFFF)
            inserted = True
    return bytes(out)


def png_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()[:24]
    return struct.unpack(">II", data[16:24])


def optimise(path: Path) -> None:
    """Shrink with pngquant/optipng/oxipng if one is installed; otherwise leave as is."""
    if shutil.which("pngquant"):
        subprocess.run(["pngquant", "--force", "--skip-if-larger", "--strip", "--quality=70-95",
                        "--output", str(path), "--", str(path)], capture_output=True)
    if shutil.which("oxipng"):
        subprocess.run(["oxipng", "-o", "3", "--strip", "safe", str(path)], capture_output=True)
    elif shutil.which("optipng"):
        subprocess.run(["optipng", "-quiet", "-o2", str(path)], capture_output=True)


# --------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------

def find_chrome() -> str:
    env = os.environ.get("CHROME")
    if env:
        return env
    for c in (
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Google Chrome Canary.app/Contents/MacOS/Google Chrome Canary",
    ):
        if os.path.exists(c):
            return c
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"):
        w = shutil.which(name)
        if w:
            return w
    raise SystemExit("no headless renderer: install Google Chrome or Chromium, or set CHROME=/path/to/chrome")


def data_uri(path: Path, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def shoot(chrome: str, html_text: str, out: Path, width: int, height: int, workdir: Path) -> None:
    workdir.mkdir(parents=True, exist_ok=True)
    src = workdir / "page.html"
    src.write_text(html_text, encoding="utf-8")
    shot = workdir / "shot.png"
    if shot.exists():
        shot.unlink()
    cmd = [
        chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
        "--no-default-browser-check", "--disable-extensions", "--mute-audio",
        f"--user-data-dir={workdir / 'profile'}", "--force-device-scale-factor=1",
        "--virtual-time-budget=3000", f"--window-size={width},{height}",
        f"--screenshot={shot}", src.as_uri(),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    if not shot.is_file():
        raise RuntimeError(f"chrome did not write a screenshot ({r.returncode}): {r.stderr[-400:]}")
    got = png_size(shot)
    if got != (width, height):
        raise RuntimeError(f"screenshot is {got[0]}x{got[1]}, expected {width}x{height}")
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(shot), str(out))


CSS = """
@font-face { font-family: "Inter"; font-weight: 400 800; font-style: normal;
  font-display: block; src: url("{font}") format("woff2"); }
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { width: 1200px; height: 630px; overflow: hidden; }
body { background: #FAFAF7; color: #0B0B0C; position: relative;
  font-family: "Inter", -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased; }
.bar { position: absolute; left: 0; top: 0; bottom: 0; width: 20px; background: #00FF66; }
.wrap { position: absolute; left: 92px; right: 84px; top: 64px; bottom: 56px;
  display: flex; flex-direction: column; }
.logo { height: 56px; width: auto; align-self: flex-start; margin-left: -18px; }
.main { flex: 1; display: flex; flex-direction: column; justify-content: center; }
.label { display: flex; align-items: center; gap: 14px; font-size: 26px; font-weight: 600;
  color: #3A3F45; letter-spacing: 0.01em; margin-bottom: 22px; }
.label i { display: block; width: 16px; height: 16px; background: #00FF66; }
h1 { font-weight: 800; letter-spacing: -0.035em; line-height: 1.06; font-size: 84px;
  max-width: 1010px; text-wrap: balance; }
.foot { border-top: 2px solid #E6E4DE; padding-top: 24px; display: flex;
  justify-content: space-between; align-items: baseline; font-size: 27px; color: #3A3F45; }
.foot b { color: #0B0B0C; font-weight: 700; }
"""

# Shrink the headline until it fits in three lines (runs inside headless Chrome
# only; the site's CSP does not apply to this throwaway page).
FIT_JS = """
document.fonts.load('800 84px Inter').then(function () {
  var h = document.querySelector('h1'), size = 84;
  function lines() { return Math.round(h.getBoundingClientRect().height / (size * 1.06)); }
  while (size > 44 && (lines() > 3 || h.scrollWidth > h.clientWidth + 1)) {
    size -= 2; h.style.fontSize = size + 'px';
  }
  document.body.setAttribute('data-ready', '1');
});
"""


def og_html(title: str, tag: str, font_uri: str, logo_uri: str) -> str:
    css = CSS.replace("{font}", font_uri)
    return (
        "<!doctype html><html lang=\"en-IN\"><head><meta charset=\"utf-8\">"
        f"<style>{css}</style></head><body>"
        "<div class=\"bar\"></div><div class=\"wrap\">"
        f"<img class=\"logo\" src=\"{logo_uri}\" alt=\"\">"
        "<div class=\"main\">"
        f"<p class=\"label\"><i></i>{html.escape(tag)}</p>"
        f"<h1>{html.escape(title)}</h1></div>"
        "<p class=\"foot\"><span><b>consumeit.in</b> · Rohtak, Haryana</span>"
        "<span>Digital marketing, India</span></p>"
        f"</div><script>{FIT_JS}</script></body></html>"
    )


def logo_html(logo_uri: str) -> str:
    return (
        "<!doctype html><html><head><meta charset=\"utf-8\"><style>"
        "*{margin:0;padding:0}html,body{width:512px;height:512px;overflow:hidden;background:#FFFFFF}"
        "body{display:flex;align-items:center;justify-content:center}"
        "img{width:420px;height:auto}"
        f"</style></head><body><img src=\"{logo_uri}\" alt=\"\"></body></html>"
    )


def render_key(title: str, tag: str) -> str:
    raw = "\n".join([TEMPLATE_VERSION, title, tag, hashlib.md5(LOGO_SVG.read_bytes()).hexdigest()])
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()[:16]


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def plan(pages: list[tuple[str, Path]]) -> list[dict]:
    jobs = []
    for url, p in pages:
        rel = p.relative_to(ROOT).as_posix()
        text = p.read_text(encoding="utf-8")
        title, tag = headline(rel, text), label(rel)
        name = slug(rel) + ".png"
        jobs.append({
            "url": url, "rel": rel, "path": p, "title": title, "label": tag,
            "out": OUT / name, "image": "/" + (OUT / name).relative_to(ROOT).as_posix(),
            "key": render_key(title, tag),
        })
    return jobs


def load_manifest() -> dict:
    try:
        return json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def write_manifest(data: dict) -> None:
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(dict(sorted(data.items())), indent=2) + "\n", encoding="utf-8")


# --------------------------------------------------------------------------
# Writing the image into each page's <head> (--apply, checked by --check)
# --------------------------------------------------------------------------
SHARED_OG = f"{ORIGIN}/assets/img/og-image.png"
STAMP_BLOCK = re.compile(r"<!-- @stamp (\S+).*?<!-- @/stamp \1 -->", re.S)
META_RE = {
    "og:image": re.compile(r'(<meta\s+property="og:image"\s+content=")[^"]*(")'),
    "twitter:image": re.compile(r'(<meta\s+name="twitter:image"\s+content=")[^"]*(")'),
    "og:image:alt": re.compile(r'(<meta\s+property="og:image:alt"\s+content=")[^"]*(")'),
    "twitter:image:alt": re.compile(r'(<meta\s+name="twitter:image:alt"\s+content=")[^"]*(")'),
}
# Pages whose <head> is written by another tool, and pages that keep a hand-written alt.
GENERATED = ("industries.html", "industries/")
KEEP_ALT = {"index.html"}


def alt_text(title: str) -> str:
    return html.escape(f"{title.rstrip('.!?')}, from Consumeit, a digital marketing agency in Rohtak, Haryana", quote=True)


def applied(job: dict, text: str) -> str:
    """Return the page text with its own OG image (and alt text) written in."""
    url = ORIGIN + job["image"]
    out = META_RE["og:image"].sub(lambda m: m.group(1) + url + m.group(2), text, count=1)
    out = META_RE["twitter:image"].sub(lambda m: m.group(1) + url + m.group(2), out, count=1)
    if job["rel"] not in KEEP_ALT:
        alt = alt_text(job["title"])
        out = META_RE["og:image:alt"].sub(lambda m: m.group(1) + alt + m.group(2), out, count=1)
        out = META_RE["twitter:image:alt"].sub(lambda m: m.group(1) + alt + m.group(2), out, count=1)
    # JSON-LD image / primaryImageOfPage outside the stamped partials (the shared
    # Organization image inside ld-org stays as it is).
    parts, last = [], 0
    for m in STAMP_BLOCK.finditer(out):
        parts.append(out[last:m.start()].replace(SHARED_OG, url))
        parts.append(m.group(0))
        last = m.end()
    parts.append(out[last:].replace(SHARED_OG, url))
    return "".join(parts)


def apply_targets(jobs: list) -> list:
    return [j for j in jobs if j["out"].is_file() and not j["rel"].startswith(GENERATED)]


def build_logo(chrome: str, tmp: Path) -> None:
    shoot(chrome, logo_html(data_uri(LOGO_SVG, "image/svg+xml")), LOGO_512, 512, 512, tmp / "logo")
    optimise(LOGO_512)
    print(f"wrote {LOGO_512.relative_to(ROOT)} ({LOGO_512.stat().st_size // 1024} KB)")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--only", nargs="+", metavar="PAGE", help="render just these pages")
    ap.add_argument("--force", action="store_true", help="re-render even if unchanged")
    ap.add_argument("--check", action="store_true", help="exit 1 if anything is missing or stale")
    ap.add_argument("--list", action="store_true", help="print path, label and headline")
    ap.add_argument("--prune", action="store_true", help="delete og PNGs no page uses")
    ap.add_argument("--logo", action="store_true", help="also build assets/img/logo/logo-512.png")
    ap.add_argument("--jobs", type=int, default=4, help="parallel Chrome processes (default 4)")
    ap.add_argument("--apply", action="store_true",
                    help="write each page's own image into its og:/twitter: tags and JSON-LD")
    args = ap.parse_args()

    pages = [page_from_arg(a) for a in args.only] if args.only else collect_pages()
    jobs = plan(pages)

    if args.list:
        for j in jobs:
            print(f"{j['rel']:<52} [{j['label']}] {j['title']} ({len(j['title'])})")
        return 0

    manifest = load_manifest()
    if args.check:
        bad = []
        for j in jobs:
            if png_key(j["out"]) != j["key"]:
                bad.append(f"{j['rel']}: {j['out'].relative_to(ROOT)} missing or out of date")
            if manifest.get(j["url"]) != j["image"]:
                bad.append(f"{j['rel']}: manifest entry missing or wrong")
        for j in apply_targets(jobs):
            page = j["path"].read_text(encoding="utf-8")
            if applied(j, page) != page:
                bad.append(f"{j['rel']}: og:image tags not pointing at its own image (run --apply)")
        for b in bad:
            print(b)
        print(f"{len(jobs)} pages checked, {len(bad)} problem(s)")
        return 1 if bad else 0

    chrome = find_chrome()
    font_uri = data_uri(FONT, "font/woff2")
    logo_uri = data_uri(LOGO_SVG, "image/svg+xml")
    todo = [j for j in jobs if args.force or png_key(j["out"]) != j["key"]]

    with tempfile.TemporaryDirectory(prefix="make-og-") as tmpname:
        tmp = Path(tmpname)
        if args.logo or not LOGO_512.is_file():
            build_logo(chrome, tmp)

        def run(i_job):
            i, j = i_job
            shoot(chrome, og_html(j["title"], j["label"], font_uri, logo_uri), j["out"], W, H, tmp / f"w{i}")
            optimise(j["out"])
            j["out"].write_bytes(png_with_key(j["out"].read_bytes(), j["key"]))
            return j

        failed = 0
        with cf.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
            futs = {pool.submit(run, (i, j)): j for i, j in enumerate(todo)}
            for f in cf.as_completed(futs):
                j = futs[f]
                try:
                    f.result()
                except Exception as e:  # noqa: BLE001 - report and carry on
                    failed += 1
                    print(f"FAILED {j['rel']}: {e}")
                    continue
                kb = j["out"].stat().st_size / 1024
                warn = "  (over 150 KB)" if j["out"].stat().st_size > MAX_BYTES else ""
                print(f"wrote {j['out'].relative_to(ROOT)} {kb:.0f} KB  \"{j['title']}\"{warn}")

    for j in jobs:
        if j["out"].is_file():
            manifest[j["url"]] = j["image"]
    if not args.only:
        keep = {j["url"] for j in jobs}
        manifest = {u: i for u, i in manifest.items() if u in keep}
    write_manifest(manifest)

    if args.prune and not args.only:
        used = {Path(i).name for i in manifest.values()}
        for png in OUT.glob("*.png"):
            if png.name not in used:
                png.unlink()
                print(f"pruned {png.relative_to(ROOT)}")

    if args.apply:
        for j in apply_targets(jobs):
            page = j["path"].read_text(encoding="utf-8")
            new = applied(j, page)
            if new != page:
                j["path"].write_text(new, encoding="utf-8")
                print(f"applied {j['rel']} -> {j['image']}")

    print(f"{len(jobs)} pages, {len(todo)} rendered, {len(jobs) - len(todo)} unchanged, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

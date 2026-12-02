#!/usr/bin/env python3
"""Build the industry pages (programmatic SEO) from data + one template.

    python3.13 tools/build_industries.py            gates, render, stamp, write
    python3.13 tools/build_industries.py --check    gates only; exit 1 if any
                                                    output would change

Inputs (not served, skipped by stamp.py and build.py):

    _data/industries/<slug>.json      one file per industry (fields below)
    _templates/industry.tmpl          layout of one industry page
    _templates/industries-hub.tmpl    layout of the /industries.html hub

Outputs (committed, fully stamped):

    industries/<slug>.html            one page per data file
    industries.html                   the hub, listing every page

The template holds only markup, headings that are the same on every page, and
labels. Every sentence of prose comes from the data file, and the industry
name is never pasted into a template sentence (SEO_STRATEGY.md 7.4).

Anti-thin gates (the script exits 1 and writes nothing when one fails):

  * required fields and their minimums (SEO_STRATEGY.md 7.3)
  * >= 900 words of body text that come from the data file (headings and
    labels in the template, partials, breadcrumb and CTA are not counted)
  * word 5-gram Jaccard similarity < 0.25 between any two pages, measured on
    the whole visible <main> text minus partials; the worst pair is printed
  * page checks: one <h1>, title 50-60 chars, description 140-160 chars,
    unique titles, every JSON-LD block parses, FAQPage text == visible FAQ
    text, no inline <script> except application/ld+json, internal links
    resolve to a file (or to a FIXED URL that another page owner is building)

It also warns when a compliance source was last checked more than 180 days
ago, and prints rows for the DATA array in assets/js/search.js.

After writing, the outputs are stamped in memory with tools/stamp.py (only
these files), so `stamp.py --check` stays clean. Run build_sitemap.py
afterwards when pages are added, removed or switched to draft.

Inline markup allowed in data strings: [anchor](/path.html) for a link and
*text* for the italic serif accent (H1/H2/CTA headings only).

Needs Python 3.10+ (python3.13 on the dev machine).
"""
from __future__ import annotations

import datetime as dt
import html
import json
import re
import sys
from html.parser import HTMLParser
from itertools import combinations
from pathlib import Path

sys.dont_write_bytecode = True  # keep tools/ free of __pycache__
sys.path.insert(0, str(Path(__file__).resolve().parent))
import stamp  # noqa: E402

ROOT = stamp.ROOT
DATA_DIR = ROOT / "_data" / "industries"
TEMPLATE = ROOT / "_templates" / "industry.tmpl"
HUB_TEMPLATE = ROOT / "_templates" / "industries-hub.tmpl"
OUT_DIR = ROOT / "industries"
HUB_OUT = ROOT / "industries.html"
ORIGIN = "https://www.consumeit.in"

TODAY = dt.date.today()
MIN_BODY_WORDS = 900
MAX_JACCARD = 0.25
STALE_DAYS = 180
# Pages other agents own that may not exist yet when this runs (fixed URL plan).
FIXED_URLS = {
    "/industries.html",
    "/blog.html",
    "/blog/how-to-choose-digital-marketing-agency-india.html",
    "/about.html",
    # Wave 2 URL plan (blog posts, free tools, glossary, methodology)
    "/blog/how-long-does-seo-take.html",
    "/blog/agency-vs-freelancer-vs-in-house.html",
    "/blog/google-business-profile-guide-india.html",
    "/blog/reels-plan-local-business.html",
    "/blog/meta-ads-budget-india.html",
    "/blog/website-cost-india.html",
    "/blog/social-media-marketing-cost-india.html",
    "/blog/advertising-rules-coaching-clinics-india.html",
    "/free-tools.html",
    "/free-tools/whatsapp-link-generator.html",
    "/free-tools/ad-budget-gst-calculator.html",
    "/free-tools/utm-builder.html",
    "/glossary.html",
    "/how-we-work.html",
}
SERVICE_NAMES = {
    "digital-marketing": "Social media marketing and ads",
    "seo": "SEO services",
    "web-development": "Website design and development",
    "branding-design": "Branding, video and design",
    "ai-automation": "AI automation for marketing",
}

# --------------------------------------------------------------------------
# A very small template language
#   {{ a.b }}            HTML-escaped value
#   {{ a.b | rich }}     escaped, then [x](/y) links and *em* applied
#   {{ a.b | plain }}    markup removed, escaped
#   {{{ a.b }}}          raw (pre-built HTML or JSON-LD)
#   {% for x in a.b %} ... {% endfor %}   loop.n, loop.nn ("01"), loop.last
#   {% if a.b %} ... {% else %} ... {% endif %}
# --------------------------------------------------------------------------
TOKEN = re.compile(r"(\{\{\{.*?\}\}\}|\{\{.*?\}\}|\{%.*?%\})", re.S)
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
EM = re.compile(r"\*([^*]+)\*")


def rich(text: str) -> str:
    out = html.escape(str(text), quote=False)
    out = LINK.sub(lambda m: f'<a href="{html.escape(m.group(2))}">{m.group(1)}</a>', out)
    return EM.sub(r'<em class="ser">\1</em>', out)


def plain(text: str) -> str:
    return EM.sub(r"\1", LINK.sub(r"\1", str(text)))


def parse(src: str):
    """Turn template text into a nested list of nodes."""
    root: list = []
    stack = [("root", root)]
    for part in TOKEN.split(src):
        if not part:
            continue
        body = stack[-1][1]
        if part.startswith("{{{"):
            body.append(("raw", part[3:-3].strip()))
        elif part.startswith("{{"):
            expr, _, filt = part[2:-2].partition("|")
            body.append(("var", expr.strip(), filt.strip()))
        elif part.startswith("{%"):
            words = part[2:-2].split()
            tag = words[0]
            if tag == "for":
                node = ("for", words[1], words[3], [])
                body.append(node)
                stack.append(("for", node[3]))
            elif tag == "if":
                node = ("if", words[1], [], [])
                body.append(node)
                stack.append(("if", node[2], node))
            elif tag == "else":
                kind, _, node = stack.pop()
                stack.append(("else", node[3], node))
            elif tag in ("endfor", "endif"):
                stack.pop()
            else:
                raise SystemExit(f"template: unknown tag {tag!r}")
        else:
            body.append(("text", part))
    if len(stack) != 1:
        raise SystemExit("template: unclosed {% for %} or {% if %}")
    return root


def lookup(ctx: list, expr: str):
    head, *rest = expr.split(".")
    for scope in reversed(ctx):
        if head in scope:
            val = scope[head]
            break
    else:
        raise SystemExit(f"template: unknown name {expr!r}")
    for key in rest:
        # A missing key is falsy (for {% if %}); printing one is caught by the data checks.
        val = val[int(key)] if isinstance(val, list) else val.get(key)
    return val


def run(nodes, ctx: list) -> str:
    out = []
    for node in nodes:
        kind = node[0]
        if kind == "text":
            out.append(node[1])
        elif kind == "raw":
            out.append(str(lookup(ctx, node[1])))
        elif kind == "var":
            val = lookup(ctx, node[1])
            filt = node[2]
            if filt == "rich":
                out.append(rich(val))
            elif filt == "plain":
                out.append(html.escape(plain(val)))
            elif filt == "":
                out.append(html.escape(str(val)))
            else:
                raise SystemExit(f"template: unknown filter {filt!r}")
        elif kind == "for":
            items = lookup(ctx, node[2])
            for i, item in enumerate(items):
                loop = {"n": i + 1, "nn": f"{i + 1:02d}", "first": i == 0, "last": i == len(items) - 1}
                out.append(run(node[3], ctx + [{node[1]: item, "loop": loop}]))
        elif kind == "if":
            out.append(run(node[2] if lookup(ctx, node[1]) else node[3], ctx))
    return "".join(out)


def render(template: Path, context: dict) -> str:
    return run(parse(template.read_text(encoding="utf-8")), [context])


# --------------------------------------------------------------------------
# Data checks
# --------------------------------------------------------------------------
WORD = re.compile(r"[a-z0-9]+(?:['’][a-z]+)?")


def words(text: str) -> list:
    return WORD.findall(plain(text).lower())


class Problems(list):
    def add(self, where: str, msg: str) -> None:
        self.append(f"{where}: {msg}")


def check_data(d: dict, slug: str, slugs: set, p: Problems) -> None:
    w = f"_data/industries/{slug}.json"
    need = ["slug", "name", "name_plural", "audience_type", "title", "meta_description", "h1",
            "lede", "intro", "card_summary", "pain_points", "channels", "skip", "formats", "kpis",
            "kpi_note", "plan_90", "seasonality", "season_calendar", "compliance", "faqs",
            "services", "sibling_industries", "related_posts", "primary_kw", "secondary_kws",
            "status", "h2", "cta", "last_reviewed", "date_published", "glance",
            "channels_answer", "formats_answer", "plan_answer", "author_answer", "compare",
            "related_links"]
    for k in need:
        if k not in d or d[k] in ("", [], None):
            p.add(w, f"missing field {k!r}")
    if p and any(x.startswith(w) for x in p):
        return
    if d["slug"] != slug:
        p.add(w, f"slug {d['slug']!r} does not match the file name")
    if d["status"] not in ("live", "draft"):
        p.add(w, "status must be 'live' or 'draft'")
    if not 50 <= len(d["title"]) <= 60:
        p.add(w, f"title is {len(d['title'])} chars (50-60)")
    if not 140 <= len(d["meta_description"]) <= 160:
        p.add(w, f"meta_description is {len(d['meta_description'])} chars (140-160)")
    intro_words = sum(len(words(x)) for x in d["intro"])
    if intro_words < 80:
        p.add(w, f"intro has {intro_words} words (>= 80)")
    if len(d["pain_points"]) < 4:
        p.add(w, "pain_points needs >= 4")
    if not 3 <= len(d["channels"]) <= 6:
        p.add(w, "channels needs 3-6")
    for c in d["channels"]:
        if not all(c.get(k) for k in ("channel", "why", "priority")):
            p.add(w, f"channel needs channel/why/priority: {c}")
    for s in d["skip"]:
        if not (s.get("channel") and s.get("why")):
            p.add(w, f"skip item needs channel and why: {s}")
    if not 5 <= len(d["formats"]) <= 8:
        p.add(w, "formats needs 5-8")
    for f in d["formats"]:
        if not (f.get("format") and f.get("example_topic")):
            p.add(w, f"format needs format and example_topic: {f}")
    if not 3 <= len(d["kpis"]) <= 5:
        p.add(w, "kpis needs 3-5")
    if len(d["plan_90"]) != 3:
        p.add(w, "plan_90 needs exactly 3 phases")
    for ph in d["plan_90"]:
        if not (ph.get("phase") and ph.get("weeks") and len(ph.get("actions", [])) >= 3):
            p.add(w, f"plan phase needs phase, weeks and >= 3 actions: {ph.get('phase')}")
    if not d["compliance"]:
        p.add(w, "compliance needs >= 1 rule")
    for c in d["compliance"]:
        for k in ("rule", "plain_meaning", "source_label", "source_url", "last_checked"):
            if not c.get(k):
                p.add(w, f"compliance item missing {k}: {c.get('rule')}")
        if not str(c.get("source_url", "")).startswith("https://"):
            p.add(w, f"compliance source_url must be https: {c.get('source_url')}")
        try:
            checked = dt.date.fromisoformat(c["last_checked"])
            if (TODAY - checked).days > STALE_DAYS:
                print(f"warning: {w}: '{c['rule']}' last checked {checked} (> {STALE_DAYS} days)")
        except (KeyError, ValueError):
            p.add(w, f"last_checked must be YYYY-MM-DD: {c.get('last_checked')}")
    if not 5 <= len(d["faqs"]) <= 7:
        p.add(w, "faqs needs 5-7")
    for f in d["faqs"]:
        n = len(words(f["a"]))
        if n < 40:
            p.add(w, f"FAQ answer has {n} words (>= 40): {f['q']}")
    for s in d["services"]:
        if not (ROOT / "services" / f"{s['slug']}.html").is_file():
            p.add(w, f"service {s['slug']!r} has no services/{s['slug']}.html")
        if not (s.get("anchor") and s.get("why")):
            p.add(w, f"service needs anchor and why: {s}")
    if not 2 <= len(d["services"]) <= 4:
        p.add(w, "services needs 2-4")
    for s in d["sibling_industries"]:
        if s not in slugs:
            p.add(w, f"sibling_industries {s!r} has no data file")
        if s == slug:
            p.add(w, "sibling_industries lists the page itself")
    for r in d["related_posts"] + d["related_links"]:
        url = r["url"]
        if url not in FIXED_URLS and not (ROOT / url.lstrip("/")).is_file():
            p.add(w, f"related link {url} does not exist")
        if not (r.get("title") and r.get("summary")):
            p.add(w, f"related item needs title and summary: {url}")
    for k in ("rule_body", "main_channel", "busy_season"):
        if not d["compare"].get(k):
            p.add(w, f"compare.{k} missing")
    for k in ("channels_answer", "formats_answer", "plan_answer", "author_answer"):
        n = len(words(d[k]))
        if not 12 <= n <= 60:
            p.add(w, f"{k} has {n} words (12-60: a direct one- or two-sentence answer)")
    for k in ("short", "pains", "channels", "formats", "rules", "kpis", "plan", "season", "services", "faq",
              "proof", "author"):
        if not d["h2"].get(k):
            p.add(w, f"h2.{k} missing")
    for k in ("h2", "lede"):
        if not d["cta"].get(k):
            p.add(w, f"cta.{k} missing")


def body_strings(d: dict) -> list:
    """Every data string rendered into the page body (for the word gate)."""
    out = [d["h1"], d["lede"], *d["intro"], *d["h2"].values(), d["seasonality_intro"] if d.get("seasonality_intro") else "",
           d["channels_answer"], d["formats_answer"], d["plan_answer"], d["author_answer"]]
    for x in d["pain_points"]:
        out += [x["title"], x["body"]]
    for x in d["channels"]:
        out += [x["channel"], x["why"]]
    for x in d["skip"]:
        out += [x["channel"], x["why"]]
    for x in d["formats"]:
        out += [x["format"], x["example_topic"]]
    for x in d["compliance"]:
        out += [x["rule"], x["plain_meaning"], x.get("note", "")]
    for x in d["kpis"]:
        out += [x["metric"], x["why"]]
    out.append(d["kpi_note"])
    for x in d["plan_90"]:
        out += [x["phase"], *x["actions"]]
    out += list(d["seasonality"]) if isinstance(d["seasonality"], list) else [d["seasonality"]]
    for x in d["season_calendar"]:
        out += [x["months"], x["what"]]
    for x in d["services"]:
        out += [x["anchor"], x["why"]]
    for x in d["faqs"]:
        out += [x["q"], x["a"]]
    out += [x["value"] for x in d["glance"]]
    out += [d["cta"]["h2"], d["cta"]["lede"]]
    return [s for s in out if s]


# --------------------------------------------------------------------------
# Page checks on rendered HTML
# --------------------------------------------------------------------------
STAMPED = re.compile(r"<!-- @stamp ([a-z0-9-]+)[^>]*-->.*?<!-- @/stamp \1 -->", re.S)


class Text(HTMLParser):
    """Collects visible text of <main>, skipping given ids/classes."""

    SKIP_TAGS = {"script", "style", "svg"}
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

    def __init__(self, skip_ids=(), skip_classes=()):
        super().__init__(convert_charrefs=True)
        self.skip_ids, self.skip_classes = set(skip_ids), set(skip_classes)
        self.depth_main = 0
        self.skip_stack: list = []
        self.stack: list = []
        self.parts: list = []

    def handle_starttag(self, tag, attrs):
        if tag in self.VOID:
            return
        a = dict(attrs)
        skip = (tag in self.SKIP_TAGS or a.get("id") in self.skip_ids
                or bool(set((a.get("class") or "").split()) & self.skip_classes))
        self.stack.append((tag, skip))
        if tag == "main":
            self.depth_main += 1

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        while self.stack:
            t, _ = self.stack.pop()
            if t == "main":
                self.depth_main -= 1
            if t == tag:
                break

    def handle_data(self, data):
        if self.depth_main and not any(s for _, s in self.stack):
            self.parts.append(data)

    def text(self) -> str:
        return re.sub(r"\s+", " ", " ".join(self.parts)).strip()


def main_text(page: str, **skip) -> str:
    t = Text(**skip)
    t.feed(STAMPED.sub("", page))
    return t.text()


def shingles(text: str, n: int = 5) -> set:
    w = words(text)
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0


HEAD_TITLE = re.compile(r"<title>([^<]*)</title>")
HEAD_DESC = re.compile(r'<meta name="description" content="([^"]*)">')
LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
SCRIPT = re.compile(r"<script\b([^>]*)>", re.I)
HREF = re.compile(r'\bhref="([^"]+)"')
EVENT_ATTR = re.compile(r"\son[a-z]+\s*=", re.I)


def check_page(rel: str, page: str, p: Problems, faqs: list | None) -> None:
    unstamped = STAMPED.sub("", page)
    if len(re.findall(r"<h1\b", page)) != 1:
        p.add(rel, "must have exactly one <h1>")
    title = html.unescape(HEAD_TITLE.search(page).group(1))
    desc = html.unescape(HEAD_DESC.search(page).group(1))
    if not 50 <= len(title) <= 60:
        p.add(rel, f"title {len(title)} chars")
    if not 140 <= len(desc) <= 160:
        p.add(rel, f"description {len(desc)} chars")
    for m in SCRIPT.finditer(unstamped):
        if 'type="application/ld+json"' not in m.group(1):
            p.add(rel, f"inline/extra <script{m.group(1)}> outside the stamped partials")
    if EVENT_ATTR.search(unstamped):
        p.add(rel, "inline event handler attribute")
    graphs = []
    for block in LD.findall(page):
        try:
            graphs.append(json.loads(block))
        except json.JSONDecodeError as e:
            p.add(rel, f"JSON-LD does not parse: {e}")
    for href in HREF.findall(unstamped):
        if href.startswith(("http://", "https://", "mailto:", "tel:", "#")):
            continue
        path = href.split("#")[0].split("?")[0]
        if not path.startswith("/"):
            p.add(rel, f"relative href {href}")
            continue
        if path == "/" or path in FIXED_URLS:
            continue
        if not (ROOT / path.lstrip("/")).is_file() and not path.startswith("/industries/"):
            p.add(rel, f"broken internal link {href}")
    if faqs is not None:
        nodes = [n for g in graphs for n in (g.get("@graph", [g]))]
        fq = [n for n in nodes if n.get("@type") == "FAQPage"]
        if len(fq) != 1:
            p.add(rel, "needs exactly one FAQPage node")
            return
        pairs = [(q["name"], q["acceptedAnswer"]["text"]) for q in fq[0]["mainEntity"]]
        visible = [(html.unescape(re.sub(r"<[^>]+>", "", q)).strip(), html.unescape(re.sub(r"<[^>]+>", "", a)).strip())
                   for q, a in re.findall(r'<button class="faq__q"[^>]*><span>(.*?)</span>.*?<div class="faq__a"[^>]*><div><p>(.*?)</p></div></div>', page, re.S)]
        if pairs != visible:
            p.add(rel, "FAQPage JSON-LD text differs from the visible FAQ")


# --------------------------------------------------------------------------
# Context building
# --------------------------------------------------------------------------
def fmt_date(iso: str) -> str:
    d = dt.date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b %Y')}"


def ld(obj) -> str:
    return json.dumps(obj, indent=2, ensure_ascii=False).replace("</", "<\\/")


def lower_name(name: str) -> str:
    """Lower-case a name for use mid-sentence, keeping acronyms such as CA and D2C."""
    return " ".join(w if sum(ch.isupper() for ch in w) > 1 or any(ch.isdigit() for ch in w) else w.lower()
                    for w in name.split())


def citations(d: dict) -> list:
    """One CreativeWork per distinct rule source (the visible 'Rules we follow' table)."""
    out, seen = [], set()
    for c in d["compliance"]:
        if c["source_url"] in seen:
            continue
        seen.add(c["source_url"])
        out.append({"@type": "CreativeWork", "name": c["source_label"], "url": c["source_url"]})
    return out


def page_ld(d: dict, sib: dict, image: str = "") -> str:
    url = f"{ORIGIN}/industries/{d['slug']}.html"
    graph = [
        {
            "@type": "WebPage",
            "@id": f"{url}#webpage",
            "url": url,
            "name": d["title"],
            "description": d["meta_description"],
            "inLanguage": "en-IN",
            "isPartOf": {"@id": f"{ORIGIN}/#website"},
            "about": {"@id": f"{url}#service"},
            "breadcrumb": {"@id": f"{url}#breadcrumb"},
            "author": {"@id": f"{ORIGIN}/about.html#founder"},
            "publisher": {"@id": f"{ORIGIN}/#organization"},
            "datePublished": d["date_published"],
            "dateModified": d["last_reviewed"],
            "lastReviewed": d["last_reviewed"],
            "reviewedBy": {"@id": f"{ORIGIN}/about.html#founder"},
            "primaryImageOfPage": {"@type": "ImageObject", "url": image, "width": 1200, "height": 630},
            "citation": citations(d),
        },
        {
            "@type": "Service",
            "@id": f"{url}#service",
            "name": f"Digital marketing for {lower_name(d['name_plural'])}",
            "serviceType": f"Digital marketing for {lower_name(d['name_plural'])}",
            "description": d["meta_description"],
            "url": url,
            "provider": {"@id": f"{ORIGIN}/#organization"},
            "audience": {"@type": "BusinessAudience", "audienceType": d["audience_type"]},
            "areaServed": [
                {"@type": "Country", "name": "India"},
                {"@type": "State", "name": "Haryana",
                 "containedInPlace": {"@type": "Country", "name": "India"}},
            ],
            "hasOfferCatalog": {
                "@type": "OfferCatalog",
                "name": f"Consumeit services for {lower_name(d['name_plural'])}",
                "itemListElement": [
                    {"@type": "Offer",
                     "itemOffered": {"@type": "Service", "name": SERVICE_NAMES.get(s["slug"], s["anchor"]),
                                     "url": f"{ORIGIN}/services/{s['slug']}.html"}} for s in d["services"]
                ],
            },
            "isRelatedTo": [
                {"@type": "Service", "name": SERVICE_NAMES.get(s["slug"], s["anchor"]),
                 "url": f"{ORIGIN}/services/{s['slug']}.html"} for s in d["services"]
            ],
        },
        {
            "@type": "BreadcrumbList",
            "@id": f"{url}#breadcrumb",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{ORIGIN}/"},
                {"@type": "ListItem", "position": 2, "name": "Industries", "item": f"{ORIGIN}/industries.html"},
                {"@type": "ListItem", "position": 3, "name": d["name"], "item": url},
            ],
        },
        {
            "@type": "FAQPage",
            "@id": f"{url}#faq",
            "url": url,
            "isPartOf": {"@id": f"{url}#webpage"},
            "mainEntity": [
                {"@type": "Question", "name": plain(f["q"]),
                 "acceptedAnswer": {"@type": "Answer", "text": plain(f["a"])}} for f in d["faqs"]
            ],
        },
    ]
    return ld({"@context": "https://schema.org", "@graph": graph})


def hub_ld(items: list, hub: dict) -> str:
    url = f"{ORIGIN}/industries.html"
    graph = [
        {
            "@type": "CollectionPage",
            "@id": f"{url}#webpage",
            "url": url,
            "name": hub["title"],
            "description": hub["description"],
            "inLanguage": "en-IN",
            "isPartOf": {"@id": f"{ORIGIN}/#website"},
            "about": {"@id": f"{ORIGIN}/#organization"},
            "breadcrumb": {"@id": f"{url}#breadcrumb"},
            "mainEntity": {"@id": f"{url}#list"},
            "author": {"@id": f"{ORIGIN}/about.html#founder"},
            "publisher": {"@id": f"{ORIGIN}/#organization"},
            "datePublished": hub["published"],
            "dateModified": hub["date"],
            "lastReviewed": hub["date"],
            "reviewedBy": {"@id": f"{ORIGIN}/about.html#founder"},
            "primaryImageOfPage": {"@type": "ImageObject", "url": og_image("industries"), "width": 1200, "height": 630},
            "citation": [{"@type": "CreativeWork", "name": c["name"], "url": c["url"]} for c in hub["citations"]],
        },
        {
            "@type": "ItemList",
            "@id": f"{url}#list",
            "name": "Industries Consumeit covers",
            "numberOfItems": len(items),
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": d["name"],
                 "url": f"{ORIGIN}/industries/{d['slug']}.html"} for i, d in enumerate(items)
            ],
        },
        {
            "@type": "BreadcrumbList",
            "@id": f"{url}#breadcrumb",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{ORIGIN}/"},
                {"@type": "ListItem", "position": 2, "name": "Industries", "item": url},
            ],
        },
        {
            "@type": "FAQPage",
            "@id": f"{url}#faq",
            "url": url,
            "isPartOf": {"@id": f"{url}#webpage"},
            "mainEntity": [
                {"@type": "Question", "name": plain(f["q"]),
                 "acceptedAnswer": {"@type": "Answer", "text": plain(f["a"])}} for f in hub["faqs"]
            ],
        },
    ]
    return ld({"@context": "https://schema.org", "@graph": graph})


def context(d: dict, all_data: dict) -> dict:
    c = dict(d)
    c["url"] = f"{ORIGIN}/industries/{d['slug']}.html"
    c["robots"] = "index, follow" if d["status"] == "live" else "noindex, follow"
    c["reviewed_human"] = fmt_date(d["last_reviewed"])
    c["siblings"] = [
        {"slug": s, "name": all_data[s]["name"], "summary": all_data[s]["card_summary"]}
        for s in d["sibling_industries"]
    ]
    c["compliance"] = [dict(x, checked_human=fmt_date(x["last_checked"])) for x in d["compliance"]]
    c["seasonality"] = d["seasonality"] if isinstance(d["seasonality"], list) else [d["seasonality"]]
    c["channels"] = sorted(d["channels"], key=lambda x: x["priority"])
    c["related"] = ([dict(r, kind=r.get("kind", "Guide")) for r in d["related_posts"]]
                    + [dict(r, kind=r.get("kind", "Page")) for r in d["related_links"]])
    c["og_image"] = og_image(f"industries-{d['slug']}")
    c["jsonld"] = page_ld(d, c["siblings"], c["og_image"])
    c["og_alt"] = (f"Digital marketing for {lower_name(d['name_plural'])}, a guide from Consumeit, "
                   "a digital marketing agency in Rohtak, Haryana")
    return c


def og_image(name: str) -> str:
    """Absolute URL of the page's own Open Graph image (tools/make_og.py), or the shared one."""
    if (ROOT / "assets/img/og" / f"{name}.png").is_file():
        return f"{ORIGIN}/assets/img/og/{name}.png"
    return f"{ORIGIN}/assets/img/og-image.png"


HUB = {
    "title": "Digital Marketing for 8 Industries in India | Consumeit",
    "description": ("Digital marketing by industry in India: coaching, schools, clinics, shops, real estate, "
                    "restaurants, D2C brands and CA firms, with rules and channels for each."),
    "published": "2026-12-02",
    "date": "2026-12-03",
    # Sources cited in the visible 'Different rules' card on the hub.
    "citations": [
        {"name": "NMC notice on ethical advertising, 6 Oct 2026", "url": "https://nmc.org.in/whats-new/download/1874"},
        {"name": "Central Consumer Protection Authority, guidelines and advisories",
         "url": "https://ccpa.doca.gov.in/guidelines.php"},
    ],
    # Rendered as the visible hub FAQ and as FAQPage JSON-LD (same text).
    "faqs": [
        {"q": "Do you work with industries that are not listed here?",
         "a": ("Yes. These eight pages cover the industries we have planned in detail, not the only ones we take on. "
               "Startups, professionals and brands in other fields can still work with us. Tell us what you sell and "
               "who buys it, and we will say honestly whether we are a good fit before any quote.")},
        {"q": "Which advertising rules apply to my industry?",
         "a": ("It depends on what you sell. Doctors follow NMC rules, coaching institutes follow the CCPA's 2024 "
               "coaching guidelines, builders follow RERA, CAs follow the ICAI Code of Ethics and food businesses "
               "follow FSSAI rules. Almost everyone is also covered by the CCPA's 2022 guidelines on misleading ads "
               "and ASCI's influencer rules. Each industry page links to the official source and shows when we last "
               "checked it.")},
        {"q": "Can you market a regulated profession like doctors or chartered accountants?",
         "a": ("It depends on the profession. For CA firms, yes, within ICAI rules: we plan education rather than "
               "promotion, such as explainer videos, accurate listings and useful articles. For doctors, the NMC's "
               "notice of 6 October 2026 says a doctor shall not engage any third party for marketing medical services "
               "(para 8.1(ii)), so we only take on work such as education content or website accuracy after you "
               "confirm with your lawyer or State Medical Council that it is allowed. We never post patient or client "
               "testimonials or buy reviews.")},
        {"q": "Is each industry page a fixed package with a fixed price?",
         "a": ("No. Each page shows a typical starting plan, not a package. We have no fixed public price list: after "
               "a short call we send a written quote for the work agreed, and any ad spend is paid separately to the "
               "platform. Our pricing page explains how a quote is put together.")},
        {"q": "How quickly will industry-specific marketing show results?",
         "a": ("We cannot promise a date, and you should be wary of anyone who does. Listing fixes and booking "
               "improvements can help within weeks, while search rankings and a following usually take months. We "
               "agree the numbers to watch at the start and report them every month, so you can judge progress "
               "yourself.")},
    ],
}


def search_rows(items: list) -> list:
    rows = ["industries|Industries we cover|Coaching, schools, clinics, shops, real estate, restaurants, D2C and CA firms.|I|"
            "industries,who do you help,which industries,sectors,niche"]
    for d in items:
        kws = ",".join(dict.fromkeys(k.lower() for k in d.get("search_keywords", [])))
        title = d.get("search_title", d["name"]).replace("|", "/")
        blurb = d.get("search_blurb", d["card_summary"]).replace("|", "/")
        rows.append(f"industries/{d['slug']}|{title}|{blurb}|I|{kws}")
    return rows


# --------------------------------------------------------------------------
def main(argv: list) -> int:
    check_only = "--check" in argv
    files = sorted(DATA_DIR.glob("*.json"))
    if not files:
        raise SystemExit(f"no data files in {DATA_DIR.relative_to(ROOT)}")
    data = {}
    for f in files:
        try:
            data[f.stem] = json.loads(f.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            raise SystemExit(f"{f.relative_to(ROOT)}: invalid JSON: {e}")

    problems = Problems()
    for slug, d in data.items():
        check_data(d, slug, set(data), problems)
    if problems:
        print("\n".join(f"FAIL {x}" for x in problems), file=sys.stderr)
        return 1

    order = sorted(data.values(), key=lambda d: d.get("order", 99))
    outputs: dict = {}
    for d in order:
        path = OUT_DIR / f"{d['slug']}.html"
        outputs[path] = render(TEMPLATE, context(d, data))
    live = [d for d in order if d["status"] == "live"]
    hub = dict(HUB, date_human=fmt_date(HUB["date"]), og_image=og_image("industries"))
    hub_ctx = {"hub": hub, "items": [dict(d, summary=d["card_summary"]) for d in live],
               "jsonld": hub_ld(live, HUB), "count": len(live)}
    outputs[HUB_OUT] = render(HUB_TEMPLATE, hub_ctx)

    # Stamp in memory, only these files.
    for path, text in outputs.items():
        outputs[path] = stamp.stamp(text, path)

    # Page checks
    titles = {}
    for path, text in outputs.items():
        rel = path.relative_to(ROOT).as_posix()
        d = data.get(path.stem) if path.parent == OUT_DIR else None
        check_page(rel, text, problems, d["faqs"] if d else HUB["faqs"])
        titles.setdefault(HEAD_TITLE.search(text).group(1), []).append(rel)
    for other in stamp.pages():
        if other in outputs:
            continue
        m = HEAD_TITLE.search(other.read_text(encoding="utf-8"))
        if m:
            titles.setdefault(m.group(1), []).append(other.relative_to(ROOT).as_posix())
    for t, where in titles.items():
        if len(where) > 1 and any(w.startswith("industries") for w in where):
            problems.add(", ".join(where), f"duplicate title {t!r}")

    # Anti-thin gates
    print("page                                   data words  main words  distinct")
    texts = {}
    for d in order:
        path = OUT_DIR / f"{d['slug']}.html"
        n = sum(len(words(s)) for s in body_strings(d))
        full = main_text(outputs[path], skip_ids={"start"}, skip_classes={"crumbs"})
        texts[d["slug"]] = full
        distinct = len(set(words(full)))
        print(f"industries/{d['slug'] + '.html':<28} {n:>10}  {len(words(full)):>10}  {distinct:>8}")
        if n < MIN_BODY_WORDS:
            problems.add(f"industries/{d['slug']}.html", f"{n} data body words (< {MIN_BODY_WORDS})")
    sh = {s: shingles(t) for s, t in texts.items()}
    pairs = sorted(((jaccard(sh[a], sh[b]), a, b) for a, b in combinations(sh, 2)), reverse=True)
    if pairs:
        j, a, b = pairs[0]
        print(f"worst 5-gram Jaccard: {j:.4f}  ({a} vs {b})  limit < {MAX_JACCARD}")
        for j, a, b in pairs:
            if j >= MAX_JACCARD:
                problems.add(f"{a} vs {b}", f"5-gram Jaccard {j:.4f} (>= {MAX_JACCARD})")

    if problems:
        print("\n".join(f"FAIL {x}" for x in problems), file=sys.stderr)
        return 1

    changed = [p for p, t in outputs.items() if not p.is_file() or p.read_text(encoding="utf-8") != t]
    if check_only:
        for p in changed:
            print(f"out of date: {p.relative_to(ROOT)}")
        print(f"{len(changed)} industry page(s) out of date")
        return 1 if changed else 0

    OUT_DIR.mkdir(exist_ok=True)
    for p in changed:
        p.write_text(outputs[p], encoding="utf-8")
        print(f"wrote {p.relative_to(ROOT)}")
    print(f"{len(changed)} file(s) written, {len(outputs) - len(changed)} unchanged")
    print("\nRows for DATA in assets/js/search.js (replace the '#industries' rows):")
    for r in search_rows(order):
        print("'" + r.replace("'", "\\'") + "',")
    if len(live) != len(order):
        print("\nnote: draft pages are noindex; run python3 tools/build_sitemap.py")
    else:
        print("\nnext: python3 tools/build_sitemap.py (if pages were added or removed)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

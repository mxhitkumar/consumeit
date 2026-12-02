#!/usr/bin/env python3
"""Regenerate sitemap.xml from the site's pages.

    python3 tools/build_sitemap.py           write sitemap.xml
    python3 tools/build_sitemap.py --check   exit 1 if sitemap.xml lists a
                                             different set of URLs (lastmod ignored)

A page is listed when it is a stamped page (same rules as tools/stamp.py) and
its <meta name="robots"> does not contain "noindex". The URL is the page's own
<link rel="canonical">. lastmod is the date of the last commit that touched the
file, or today's date if the file has uncommitted changes or is untracked.

Order: home first, then the hub pages in HUBS, then everything else A-Z by URL.
Runs on Python 3.9+.
"""
from __future__ import annotations

import datetime
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # keep tools/ free of __pycache__
sys.path.insert(0, str(Path(__file__).resolve().parent))
import stamp  # noqa: E402

ROOT = stamp.ROOT
SITEMAP = ROOT / "sitemap.xml"
ORIGIN = "https://www.consumeit.in"
HUBS = ["/service.html", "/industries.html", "/blog.html"]

ROBOTS = re.compile(r'<meta\s+name="robots"\s+content="([^"]*)"', re.I)
CANON = re.compile(r'<link\s+rel="canonical"\s+href="([^"]+)"', re.I)
LOC = re.compile(r"<loc>([^<]+)</loc>")


def indexable() -> list:
    """[(canonical_url, path)] for every page that should be in the sitemap."""
    out = []
    for p in stamp.pages():
        text = p.read_text(encoding="utf-8")
        head = text.split("</head>", 1)[0]
        robots = ROBOTS.search(head)
        if robots and "noindex" in robots.group(1).lower():
            continue
        canon = CANON.search(head)
        rel = p.relative_to(ROOT).as_posix()
        if not canon:
            raise SystemExit(f"{rel}: indexable page has no <link rel=\"canonical\">")
        url = canon.group(1)
        if not url.startswith(ORIGIN + "/"):
            raise SystemExit(f"{rel}: canonical {url} is not an absolute {ORIGIN}/ URL")
        out.append((url, p))

    def key(item):
        path = item[0][len(ORIGIN):]
        if path == "/":
            return (0, 0, path)
        if path in HUBS:
            return (1, HUBS.index(path), path)
        return (2, 0, path)

    out.sort(key=key)
    urls = [u for u, _ in out]
    dupes = {u for u in urls if urls.count(u) > 1}
    if dupes:
        raise SystemExit(f"duplicate canonicals: {sorted(dupes)}")
    return out


def git(*args) -> str:
    try:
        return subprocess.run(
            ["git", *args], cwd=ROOT, capture_output=True, text=True, check=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def lastmod(path: Path, today: str) -> str:
    rel = path.relative_to(ROOT).as_posix()
    if git("status", "--porcelain", "--", rel):  # modified, staged or untracked
        return today
    return git("log", "-1", "--format=%cs", "--", rel) or today


def render(items: list) -> str:
    today = datetime.date.today().isoformat()
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for url, path in items:
        lines += [
            "  <url>",
            f"    <loc>{url}</loc>",
            f"    <lastmod>{lastmod(path, today)}</lastmod>",
            "  </url>",
        ]
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def mismatch() -> tuple:
    """(missing_from_sitemap, extra_in_sitemap) comparing URL sets only."""
    want = [u for u, _ in indexable()]
    have = LOC.findall(SITEMAP.read_text(encoding="utf-8")) if SITEMAP.exists() else []
    return sorted(set(want) - set(have)), sorted(set(have) - set(want))


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if "--check" in args:
        missing, extra = mismatch()
        for u in missing:
            print(f"missing from sitemap.xml: {u}")
        for u in extra:
            print(f"in sitemap.xml but not an indexable page: {u}")
        print("sitemap.xml is " + ("out of date" if (missing or extra) else "up to date"))
        return 1 if (missing or extra) else 0
    items = indexable()
    SITEMAP.write_text(render(items), encoding="utf-8")
    print(f"sitemap.xml: {len(items)} URL(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

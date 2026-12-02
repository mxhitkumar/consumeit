#!/usr/bin/env python3
"""Build the deployable site into dist/ (Render publishes ./dist).

    python3 tools/build.py

Copies ONLY the public files, so repo internals (_partials/, tools/, README.md,
render.yaml, SEO_STRATEGY.md, preview.py ...) are never served:

    *.html at the root (except SKIP in stamp.py), services/, locations/,
    industries/, blog/, assets/, robots.txt, sitemap.xml, llms.txt and any
    root favicon.

It fails (exit 1, nothing half-built left behind) if:
  * a page is out of date with its partials (same as stamp.py --check),
  * a stamped page lives somewhere this whitelist would not copy,
  * sitemap.xml lists a different set of URLs than the indexable pages.

It does not rewrite or stamp anything: stamp and regenerate the sitemap
locally, commit, then deploy. Runs on Python 3.9+ with no packages.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # keep tools/ free of __pycache__
sys.path.insert(0, str(Path(__file__).resolve().parent))
import stamp  # noqa: E402
import build_sitemap  # noqa: E402

ROOT = stamp.ROOT
DIST = ROOT / "dist"
DIRS = ["services", "locations", "industries", "blog", "assets"]
FILES = ["robots.txt", "sitemap.xml", "llms.txt", "favicon.ico", "favicon.svg"]
REQUIRED = ["index.html", "404.html", "robots.txt", "sitemap.xml", "assets"]
IGNORE = shutil.ignore_patterns(".DS_Store", "Thumbs.db", "*.md", "*.py", "*.pyc", "__pycache__", "*.map")


def fail(msg: str) -> None:
    print(f"build failed: {msg}", file=sys.stderr)
    sys.exit(1)


def main() -> int:
    for name in REQUIRED:
        if not (ROOT / name).exists():
            fail(f"{name} is missing")

    stale = stamp.stale_pages()
    if stale:
        for p in stale:
            print(f"out of date: {p.relative_to(ROOT)}", file=sys.stderr)
        fail(f"{len(stale)} page(s) out of date. Run: python3.13 tools/stamp.py")

    outside = [
        p.relative_to(ROOT).as_posix()
        for p in stamp.pages()
        if len(p.relative_to(ROOT).parts) > 1 and p.relative_to(ROOT).parts[0] not in DIRS
    ]
    if outside:
        fail(f"pages outside the deploy whitelist {DIRS}: {outside}. Add the folder to DIRS in tools/build.py")

    missing, extra = build_sitemap.mismatch()
    if missing or extra:
        for u in missing:
            print(f"missing from sitemap.xml: {u}", file=sys.stderr)
        for u in extra:
            print(f"in sitemap.xml but not an indexable page: {u}", file=sys.stderr)
        fail("sitemap.xml is out of date. Run: python3 tools/build_sitemap.py")

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()

    count = 0
    for p in sorted(ROOT.glob("*.html")):
        if p.name in stamp.SKIP:
            continue
        shutil.copy2(p, DIST / p.name)
        count += 1
    for name in DIRS:
        src = ROOT / name
        if src.is_dir():
            shutil.copytree(src, DIST / name, ignore=IGNORE)
            count += sum(1 for f in (DIST / name).rglob("*") if f.is_file())
    for name in FILES:
        src = ROOT / name
        if src.is_file():
            shutil.copy2(src, DIST / name)
            count += 1

    print(f"dist/: {count} file(s) ready to publish")
    return 0


if __name__ == "__main__":
    sys.exit(main())

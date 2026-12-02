#!/usr/bin/env python3
"""Add or update ?v=<hash> on every CSS and JS reference, for cache busting.

    python3.13 tools/version_assets.py            rewrite references in place
    python3.13 tools/version_assets.py --check    exit 1 if any reference is missing
                                                  its ?v= or the hash is stale
    python3.13 tools/version_assets.py --list     print each asset and its hash
    python3.13 tools/version_assets.py --root DIR run on another copy of the site

Render serves /assets/* with a week-long Cache-Control, so a returning visitor
can keep an old site.css after a deploy. Every href="/assets/css/NAME.css" and
src="/assets/js/PATH.js" therefore gets ?v=<first 8 hex of the MD5 of that
file's content>. Change the file and the URL changes; leave it alone and the
URL stays the same.

Files rewritten, in this order:
  1. _partials/*.html  (so a later `tools/stamp.py` copies the versioned URLs)
  2. _templates/*      (so a later `tools/build_industries.py` does the same)
  3. every page tools/stamp.py stamps (same folder rules), inside and outside
     the stamp markers

Because the partials, templates and pages get exactly the same rewrite, a run
leaves `stamp.py --check` and `build_industries.py --check` passing if they
passed before. Running it twice changes nothing the second time.

Run it after editing any CSS or JS file, after stamping, and before committing:

    python3.13 tools/stamp.py && python3.13 tools/build_industries.py \\
      && python3.13 tools/version_assets.py && python3.13 tools/validate_seo.py

Only href/src attributes with a root-relative /assets/css/*.css or
/assets/js/**/*.js URL are touched. Any other query string is left alone and
reported. A reference to a file that does not exist is reported and left alone.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # keep tools/ free of __pycache__
sys.path.insert(0, str(Path(__file__).resolve().parent))
import stamp  # noqa: E402  (only for its SKIP_DIRS / SKIP page rules)

# (href|src)="  /assets/css/x.css | /assets/js/a/b.js  [?v=hash | ?other]  "
REF = re.compile(
    r"""(?P<pre>\b(?:href|src)\s*=\s*(?P<q>["']))"""
    r"""(?P<path>/assets/(?:css/[^"'?#\s]+\.css|js/[^"'?#\s]+\.js))"""
    r"""(?P<query>\?[^"'#\s]*)?"""
    r"""(?P<frag>\#[^"'\s]*)?"""
    r"""(?P=q)""",
    re.I,
)
VQUERY = re.compile(r"^\?v=[0-9a-f]*$")


def targets(root: Path) -> list[Path]:
    out = sorted((root / "_partials").glob("*.html"))
    tdir = root / "_templates"
    if tdir.is_dir():
        out += sorted(p for p in tdir.iterdir() if p.is_file() and not p.name.startswith("."))
    for p in sorted(root.rglob("*.html")):
        rel = p.relative_to(root)
        if rel.parts[0] in stamp.SKIP_DIRS or rel.name in stamp.SKIP:
            continue
        out.append(p)
    return out


class Hasher:
    def __init__(self, root: Path):
        self.root = root
        self.cache: dict[str, str | None] = {}

    def __call__(self, url_path: str) -> str | None:
        if url_path not in self.cache:
            f = self.root / url_path.lstrip("/")
            self.cache[url_path] = (
                hashlib.md5(f.read_bytes()).hexdigest()[:8] if f.is_file() else None
            )
        return self.cache[url_path]


def rewrite(text: str, rel: str, h: Hasher, notes: list[str]) -> tuple[str, int]:
    """Return (new_text, number_of_stale_references)."""
    stale = 0

    def sub(m: re.Match) -> str:
        nonlocal stale
        path, query = m.group("path"), m.group("query") or ""
        line = text.count("\n", 0, m.start()) + 1
        digest = h(path)
        if digest is None:
            notes.append(f"{rel}:{line}: {path} does not exist; left as is")
            return m.group(0)
        if query and not VQUERY.match(query):
            notes.append(f"{rel}:{line}: {path}{query} has another query string; left as is")
            return m.group(0)
        want = f"?v={digest}"
        if query == want:
            return m.group(0)
        stale += 1
        return f"{m.group('pre')}{path}{want}{m.group('frag') or ''}{m.group('q')}"

    return REF.sub(sub, text), stale


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="exit 1 if any reference is stale")
    ap.add_argument("--list", action="store_true", help="print each referenced asset and its hash")
    ap.add_argument("--root", default=str(stamp.ROOT), help="site root (default: this repo)")
    ap.add_argument("-q", "--quiet", action="store_true", help="only print problems and the summary")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    h = Hasher(root)
    notes: list[str] = []
    changed_files, stale_refs, seen = [], 0, set()

    for f in targets(root):
        rel = f.relative_to(root).as_posix()
        text = f.read_text(encoding="utf-8")
        seen.update(m.group("path") for m in REF.finditer(text))
        new, stale = rewrite(text, rel, h, notes)
        if not stale:
            continue
        stale_refs += stale
        changed_files.append(rel)
        if args.check:
            print(f"stale: {rel} ({stale} reference(s))")
        else:
            f.write_text(new, encoding="utf-8")
            if not args.quiet:
                print(f"updated {rel} ({stale} reference(s))")

    for n in notes:
        print(f"note: {n}")
    if args.list:
        for p in sorted(seen):
            print(f"{p}?v={h(p) or 'MISSING'}")

    if args.check:
        print(f"{len(changed_files)} file(s) with {stale_refs} stale reference(s)")
        return 1 if stale_refs else 0
    print(f"{len(changed_files)} file(s) updated, {stale_refs} reference(s) versioned")
    return 0


if __name__ == "__main__":
    sys.exit(main())

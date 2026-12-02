#!/usr/bin/env python3
"""Stamp the shared page shell and components into every HTML page.

The site is plain static HTML. The head boilerplate, the organisation JSON-LD,
the header/drawer, the footer and a few trust components are identical on every
page that uses them, so they live once in _partials/ and are copied into the
pages between marker comments:

    <!-- @stamp head-common -->      ...generated...   <!-- @/stamp head-common -->
    <!-- @stamp ld-org -->           ...generated...   <!-- @/stamp ld-org -->
    <!-- @stamp header current=/ --> ...generated...   <!-- @/stamp header -->
    <!-- @stamp footer -->           ...generated...   <!-- @/stamp footer -->
    <!-- @stamp author-card -->      (also trust-strip, nap)

`<!-- @stamp NAME -->` copies _partials/NAME.html. Everything outside the markers
is the page's own content and is never touched. The opening and closing marker
must have the same indentation.

    python3.13 tools/stamp.py                     stamp all pages in place
    python3.13 tools/stamp.py --check             exit 1 if any page is out of date
    python3.13 tools/stamp.py --only a.html b/c.html   stamp just these files
    python3.13 tools/stamp.py --check --only a.html    check just these files

Edit a partial, run the script, review the diff, commit.

Navigation state. Partials mark nav links with {{cur:/href}}:
  * current=/href  -> that link gets aria-current="page"  (the page itself)
  * section=/href  -> that link gets aria-current="true"  (the page's parent)
If a header marker gives neither, pages inside a section folder get their
parent automatically (see SECTIONS), e.g. industries/clinics.html marks
/industries.html with aria-current="true".

Self-reference. A partial can wrap text in {{ifnot:self}}...{{/ifnot}}. A marker
with self=1 drops that text, e.g. `<!-- @stamp author-card self=1 -->` on
about.html leaves out the "More about the founder" link to its own section.
"""
from __future__ import annotations  # keeps `str | None` hints working on Python 3.9

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARTIALS = ROOT / "_partials"
SKIP = {"removedthings.html"}
# xxxxxxx/ is the leftover ThemeForest demo (slated for deletion), not a site page.
# _data/, _templates/ and blog-drafts/ hold sources, not pages; dist/ is build output.
SKIP_DIRS = {
    "_partials", "_data", "_templates", "tools", ".git", "xxxxxxx",
    "node_modules", "dist", "blog-drafts",
}
# Folder -> header link that is the "parent" of every page in it.
SECTIONS = {
    "services": "/service.html",
    "industries": "/industries.html",
    "blog": "/blog.html",
}

MARK = re.compile(
    r"(?P<open>(?P<indent>[ \t]*)<!-- @stamp (?P<name>[a-z0-9-]+)(?P<attrs>(?: [a-z]+=\S+)*) -->\n)"
    r"(?P<body>.*?)"
    r"(?P<close>(?P=indent)<!-- @/stamp (?P=name) -->)",
    re.S,
)
ATTR = re.compile(r" ([a-z]+)=(\S+)")
CUR = re.compile(r"\{\{cur:([^}]+)\}\}")
IFNOT = re.compile(r"\{\{ifnot:([a-z]+)\}\}(.*?)\{\{/ifnot\}\}", re.S)

_cache: dict = {}


def partial(name: str) -> str:
    if name not in _cache:
        path = PARTIALS / f"{name}.html"
        if not path.is_file():
            raise SystemExit(f"unknown partial '{name}': {path.relative_to(ROOT)} does not exist")
        _cache[name] = path.read_text(encoding="utf-8")
    return _cache[name]


def render(name: str, current: str | None, section: str | None, flags: frozenset = frozenset()) -> str:
    def cur(m: re.Match) -> str:
        href = m.group(1)
        if href == current:
            return ' aria-current="page"'
        if href == section:
            return ' aria-current="true"'
        return ""

    def ifnot(m: re.Match) -> str:
        return "" if m.group(1) in flags else m.group(2)

    return CUR.sub(cur, IFNOT.sub(ifnot, partial(name)))


def default_section(path: Path) -> str | None:
    rel = path.relative_to(ROOT)
    return SECTIONS.get(rel.parts[0]) if len(rel.parts) > 1 else None


def stamp(text: str, path: Path) -> str:
    seen = []

    def sub(m: re.Match) -> str:
        attrs = dict(ATTR.findall(m.group("attrs") or ""))
        unknown = set(attrs) - {"current", "section", "self"}
        if unknown:
            raise SystemExit(f"{path.relative_to(ROOT)}: unknown marker attribute(s) {sorted(unknown)}")
        current = attrs.get("current")
        section = attrs.get("section")
        if current is None and section is None:
            section = default_section(path)
        flags = frozenset({"self"} if attrs.get("self") == "1" else ())
        seen.append(m.group("name"))
        return m.group("open") + render(m.group("name"), current, section, flags) + m.group("close")

    out = MARK.sub(sub, text)
    if not seen:
        raise SystemExit(f"{path.relative_to(ROOT)}: no @stamp markers found")
    return out


def is_page(p: Path) -> bool:
    rel = p.relative_to(ROOT)
    return p.suffix == ".html" and rel.parts[0] not in SKIP_DIRS and rel.name not in SKIP


def pages():
    for p in sorted(ROOT.rglob("*.html")):
        if is_page(p):
            yield p


def resolve(arg: str) -> Path:
    p = Path(arg)
    p = (p if p.is_absolute() else Path.cwd() / p).resolve()
    if not p.is_file():
        alt = (ROOT / arg).resolve()
        if alt.is_file():
            p = alt
        else:
            raise SystemExit(f"--only: no such file: {arg}")
    try:
        p.relative_to(ROOT)
    except ValueError:
        raise SystemExit(f"--only: {arg} is outside {ROOT}")
    if not is_page(p):
        raise SystemExit(f"--only: {arg} is not a stampable page (skipped folder or not .html)")
    return p


def stale_pages(targets=None) -> list:
    """Return the pages whose stamped regions differ from the partials."""
    out = []
    for p in (targets if targets is not None else pages()):
        old = p.read_text(encoding="utf-8")
        if stamp(old, p) != old:
            out.append(p)
    return out


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    check = "--check" in args
    targets = None
    if "--only" in args:
        i = args.index("--only")
        files = [a for a in args[i + 1:] if not a.startswith("--")]
        if not files:
            raise SystemExit("--only needs at least one file")
        targets = [resolve(f) for f in files]
    stale = []
    for p in (targets if targets is not None else pages()):
        old = p.read_text(encoding="utf-8")
        new = stamp(old, p)
        if new != old:
            stale.append(p.relative_to(ROOT))
            if not check:
                p.write_text(new, encoding="utf-8")
    verb = "out of date" if check else "updated"
    for s in stale:
        print(f"{verb}: {s}")
    print(f"{len(stale)} page(s) {verb}")
    return 1 if (check and stale) else 0


if __name__ == "__main__":
    sys.exit(main())

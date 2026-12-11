#!/usr/bin/env python3
"""Scan a UE4 binary for console variable names and group the useful ones.

usage: scan_cvars.py <binary> [out.txt]
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

TOKEN = re.compile(
    rb"(?<![A-Za-z0-9_])((?:r|sg|t|vr|a|wp|fx|foliage|streaming|metal|SSS|GFur|Fur|Subsurface)"
    rb"[A-Za-z0-9_.]{2,70})"
)
GROUPS = {
    "fur": re.compile(r"fur", re.I),
    "subsurface": re.compile(r"sss|subsurface", re.I),
    "streaming": re.compile(r"streaming|texture|mip", re.I),
    "metal": re.compile(r"metal", re.I),
    "shadow": re.compile(r"shadow", re.I),
    "postprocess": re.compile(r"bloom|dof|depthoffield|ssao|ao|lightshaft|postprocess", re.I),
    "resolution": re.compile(r"screenpercentage|resolution|hzb|occlusion", re.I),
}


def scan(path: Path) -> set[str]:
    data = path.read_bytes()
    hits = set()
    for m in TOKEN.finditer(data):
        s = m.group(1).decode("ascii", "ignore")
        if s.endswith((".", "_")) or ".." in s:
            continue
        hits.add(s)
    return hits


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    binary = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("cvars.txt")
    hits = scan(binary)
    groups = defaultdict(list)
    for h in hits:
        for name, rx in GROUPS.items():
            if rx.search(h):
                groups[name].append(h)
    lines = [f"# {len(hits)} candidate strings from {binary.name}"]
    for name in GROUPS:
        items = sorted(set(groups[name]))
        lines.append(f"\n## {name} ({len(items)})")
        lines.extend(items)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {out} ({len(hits)} candidates)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

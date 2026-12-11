#!/usr/bin/env python3
"""Package a converted .app into an .ipa, preserving Unix modes and symlinks.

Windows ZIP tools often drop the executable bit and turn symlinks into copies,
which makes the IPA fail to install. This writes the entries by hand.

usage: package_ipa.py <Stray.app> <out.ipa>
"""
import os
import stat
import sys
import zipfile
from pathlib import Path


def add(zf: zipfile.ZipFile, src: Path, arc: str) -> None:
    st = src.lstat()
    if src.is_symlink():
        zi = zipfile.ZipInfo(arc)
        zi.create_system = 3
        zi.external_attr = (stat.S_IFLNK | 0o777) << 16
        zf.writestr(zi, os.readlink(src))
        return
    if src.is_dir():
        zi = zipfile.ZipInfo(arc.rstrip("/") + "/")
        zi.create_system = 3
        zi.external_attr = (stat.S_IFDIR | (st.st_mode & 0o777)) << 16
        zf.writestr(zi, b"")
        for child in sorted(src.iterdir()):
            add(zf, child, f"{arc.rstrip('/')}/{child.name}")
        return
    zi = zipfile.ZipInfo.from_file(src, arc)
    zi.create_system = 3
    zi.external_attr = (stat.S_IFREG | (st.st_mode & 0o7777)) << 16
    zi.compress_type = zipfile.ZIP_DEFLATED
    with open(src, "rb") as f:
        zf.writestr(zi, f.read())


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    app, out = Path(sys.argv[1]), Path(sys.argv[2])
    if not app.is_dir() or app.suffix != ".app":
        print(f"error: expected a .app directory, got {app}", file=sys.stderr)
        return 1
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", allowZip64=True) as zf:
        add(zf, app, f"Payload/{app.name}")
    print(f"wrote {out} ({out.stat().st_size / 1e9:.2f} GB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

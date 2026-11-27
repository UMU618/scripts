#!/usr/bin/env python3

from __future__ import annotations
import argparse, os
from pathlib import Path

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?", default=".", type=Path, help="Target directory")
    ap.add_argument("--ext", nargs="+", default=[".h", ".hpp", ".c", ".cc", ".cpp", ".cxx"])
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--keep-mtime", action="store_true")
    args = ap.parse_args()

    exts = {e.lower() if e.startswith(".") else "." + e.lower() for e in args.ext}
    changed = 0

    for p in sorted(args.root.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in exts:
            continue
        data = p.read_bytes()
        if b"\r\n" not in data:
            continue
        new = data.replace(b"\r\n", b"\n")
        if new == data:
            continue    # Only CR
        st = p.stat() if args.keep_mtime else None
        if args.dry_run:
            print(f"[dry] {p}")
        else:
            p.write_bytes(new)
            if st:
                os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns))
            print(p)
        changed += 1

    print(f"--- {changed} file(s) {'would be ' if args.dry_run else ''}rewritten")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

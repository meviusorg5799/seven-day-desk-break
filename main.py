#!/usr/bin/env python3
"""Write the Seven-Day Desk-Break Plan entry to the output directory.

Reads entry.txt beside this script, validates it against the gate limits
(UTF-8 text, 1-1000 characters, not only whitespace), and writes it plus a
trailing newline to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt).
"""

import hashlib
import os
import sys
from pathlib import Path


def main() -> int:
    source = Path(__file__).parent / "entry.txt"
    if not source.is_file():
        print(f"error: entry source not found: {source}", file=sys.stderr)
        return 1

    try:
        text = source.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        print(f"error: entry source is not valid UTF-8: {exc}", file=sys.stderr)
        return 1

    # The file on disk may end with a newline; the entry itself must not
    # carry trailing blank lines, so strip trailing newlines only.
    entry = text.rstrip("\n")

    if not (1 <= len(entry) <= 1000):
        print(f"error: entry is {len(entry)} characters, must be 1-1000", file=sys.stderr)
        return 1
    if not entry.strip():
        print("error: entry is only whitespace", file=sys.stderr)
        return 1

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.txt"
    payload = (entry + "\n").encode("utf-8")
    # Write atomically: a temp file in the same directory, then rename, so
    # a reader never sees a half-written entry.
    tmp_path = out_dir / ".entry.txt.tmp"
    tmp_path.write_bytes(payload)
    os.replace(tmp_path, out_path)
    digest = hashlib.sha256(payload).hexdigest()
    print(f"wrote {out_path} ({len(entry)} characters, sha256 {digest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

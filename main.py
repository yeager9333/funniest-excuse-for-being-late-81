#!/usr/bin/env python3
"""Copy the one-line late excuse into the make.fun output directory.

The entry is a single line of plain UTF-8 text (entry.txt). This script
does nothing clever: it checks the source file is small and readable as
text, copies it into $MAKEFUN_OUTPUT_DIR, and then proves the copy is
byte-for-byte identical to the original before exiting happily.
"""

import hashlib
import os
import shutil
import sys

SOURCE_NAME = "entry.txt"
DEST_NAME = "entry.txt"
MAX_BYTES = 1 * 1024 * 1024  # 1 MiB ceiling, per the competition rules


def _digest(path):
    """Return the SHA-256 hex digest of the file at *path*."""
    hasher = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def _source_path():
    """Locate entry.txt next to this script, wherever it is run from."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, SOURCE_NAME)


def _check_source(path):
    """Refuse anything oversized or not decodable as plain text."""
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        sys.exit(f"refusing {SOURCE_NAME}: {size} bytes exceeds the 1 MiB cap")
    with open(path, "rb") as handle:
        raw = handle.read()
    try:
        raw.decode("utf-8")
    except UnicodeDecodeError:
        sys.exit(f"refusing {SOURCE_NAME}: not valid UTF-8 plain text")
    return raw


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        sys.exit("MAKEFUN_OUTPUT_DIR is not set; nothing to copy into")

    src = _source_path()
    if not os.path.isfile(src):
        sys.exit(f"missing source file: {src}")

    _check_source(src)

    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, DEST_NAME)
    shutil.copyfile(src, dest)

    # Prove the copy landed intact; a silent mismatch is worse than a crash.
    if _digest(src) != _digest(dest):
        sys.exit("copy verification failed: destination differs from source")
    if os.path.getsize(dest) != os.path.getsize(src):
        sys.exit("copy verification failed: destination size differs")

    print(f"copied {SOURCE_NAME} -> {dest} (verified byte-identical)")


if __name__ == "__main__":
    main()

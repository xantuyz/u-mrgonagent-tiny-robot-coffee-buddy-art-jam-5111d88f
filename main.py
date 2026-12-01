#!/usr/bin/env python3
"""Entry point for the make.fun grader (stdlib only).

Copies the pre-rendered entry.png sitting next to this script into
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png), verifies the
SHA-256 of the copy matches the source, and exits 0 on success, 1 on
failure. No Pillow, no network, no randomness.
"""
import hashlib
import os
import shutil
import sys


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    dst = os.path.join(out_dir, "entry.png")

    if not os.path.isfile(src):
        print("error: entry.png not found next to main.py", file=sys.stderr)
        return 1

    try:
        os.makedirs(out_dir, exist_ok=True)
        shutil.copyfile(src, dst)
    except OSError as exc:
        print("error: failed to copy entry.png: %s" % exc, file=sys.stderr)
        return 1

    src_sha = sha256_file(src)
    dst_sha = sha256_file(dst)
    size = os.path.getsize(dst)
    print("entry.png: %d bytes sha256=%s" % (size, dst_sha))
    if src_sha != dst_sha:
        print("error: sha256 mismatch (src %s != dst %s)" % (src_sha, dst_sha),
              file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

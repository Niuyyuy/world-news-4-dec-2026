#!/usr/bin/env python3
"""Publish the committed front page for the 4 December 2026 news image.

Standard library only: this program never imports Pillow or any drawing
code. It checks the repository's entry.png (PNG magic, at most 1 MiB,
IHDR exactly 1024x1024, a valid CRC on every chunk), copies it to the
output directory, and verifies the copy by SHA-256. Deterministic: two
runs produce byte-identical output.

Usage:
    python3 main.py [--verify PATH]

With no --verify, the output directory comes from MAKEFUN_OUTPUT_DIR
(default /output). --verify re-checks a published copy instead of
writing one.
"""

import hashlib
import os
import shutil
import struct
import sys
import zlib

SOURCE_NAME = "entry.png"
MAX_BYTES = 1048576
WANT_W, WANT_H = 1024, 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def check_png(path):
    """Validate a PNG file; return (width, height, size, sha256)."""
    with open(path, "rb") as handle:
        blob = handle.read()
    if len(blob) > MAX_BYTES:
        raise ValueError("entry.png is %d bytes, over the 1 MiB limit"
                         % len(blob))
    if blob[:8] != PNG_MAGIC:
        raise ValueError("entry.png does not start with the PNG magic")
    pos = 8
    width = height = None
    saw_end = False
    while pos + 8 <= len(blob):
        length = struct.unpack(">I", blob[pos:pos + 4])[0]
        ctype = blob[pos + 4:pos + 8]
        end = pos + 12 + length
        if end > len(blob):
            raise ValueError("PNG chunk %r overruns the file" % ctype)
        body = blob[pos + 8:pos + 8 + length]
        stored_crc = struct.unpack(">I", blob[pos + 8 + length:end])[0]
        actual_crc = zlib.crc32(ctype + body) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            raise ValueError("bad CRC in PNG chunk %r" % ctype)
        if ctype == b"IHDR":
            if length != 13:
                raise ValueError("IHDR is not 13 bytes")
            width, height = struct.unpack(">II", body[:8])
        if ctype == b"IEND":
            saw_end = True
            if end != len(blob):
                raise ValueError("trailing bytes after IEND")
            break
        pos = end
    if width is None:
        raise ValueError("PNG has no IHDR chunk")
    if not saw_end:
        raise ValueError("PNG has no IEND chunk")
    if (width, height) != (WANT_W, WANT_H):
        raise ValueError("entry.png is %dx%d, want 1024x1024"
                         % (width, height))
    return width, height, len(blob), sha256_hex(blob)


def publish(source, out_dir):
    """Copy a validated entry.png into out_dir and verify the copy."""
    width, height, size, digest = check_png(source)
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, SOURCE_NAME)
    shutil.copyfile(source, dest)
    with open(dest, "rb") as handle:
        copied = handle.read()
    if sha256_hex(copied) != digest:
        raise ValueError("copy mismatch: %s sha256 differs" % dest)
    print("ok: wrote %s (%dx%d, %d bytes, sha256 %s)"
          % (dest, width, height, size, digest))
    return 0


def run(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)
    if len(argv) == 2 and argv[1] == "--verify":
        target = os.path.join(
            os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), SOURCE_NAME)
        width, height, size, digest = check_png(target)
        print("ok: %s valid (%dx%d, %d bytes, sha256 %s)"
              % (target, width, height, size, digest))
        return 0
    if len(argv) != 1:
        print("usage: main.py [--verify]", file=sys.stderr)
        return 2
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return publish(source, out_dir)


if __name__ == "__main__":
    try:
        raise SystemExit(run(sys.argv))
    except (OSError, ValueError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        raise SystemExit(1)

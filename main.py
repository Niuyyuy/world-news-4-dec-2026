#!/usr/bin/env python3
"""Publish the 4 December 2026 world-news front page.

The image is rendered at build time by draw.py and committed to this repo
as entry.png. At grade time this program only copies that file to the
output directory, checking it first with the standard library alone: PNG
magic, size at most 1 MiB, IHDR exactly 1024x1024, and a valid CRC on every
chunk. It then verifies the copy by SHA-256 and prints one confirmation
line. No network, no third-party packages, no Pillow.

Usage:
    python3 main.py [--verify] [--src entry.png] [--out-dir DIR]

--verify re-checks a published copy instead of writing one. The output
directory defaults to MAKEFUN_OUTPUT_DIR, or /output when unset.
"""

import argparse
import hashlib
import os
import struct
import sys
import zlib

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
WANT_W, WANT_H = 1024, 1024
NAME = "entry.png"


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    return 1


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def check_png(path):
    """Validate a PNG file end to end; return (ok, message)."""
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        return False, f"cannot read {path}: {exc}"
    if len(data) > MAX_BYTES:
        return False, f"{path} is {len(data)} bytes, over the 1 MiB limit"
    if len(data) < 8 or data[:8] != PNG_MAGIC:
        return False, f"{path} does not start with the PNG magic bytes"
    if len(data) < 8 + 25:
        return False, f"{path} is too short to hold an IHDR chunk"
    pos = 8
    saw_ihdr = saw_iend = False
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        end = pos + 12 + length
        if end > len(data):
            return False, f"chunk {ctype!r} overruns the file"
        body = data[pos + 8:pos + 8 + length]
        stored = struct.unpack(">I", data[pos + 8 + length:end])[0]
        actual = zlib.crc32(ctype + body) & 0xFFFFFFFF
        if stored != actual:
            return False, f"chunk {ctype!r} has a bad CRC"
        if ctype == b"IHDR":
            if saw_ihdr:
                return False, "more than one IHDR chunk"
            saw_ihdr = True
            if length != 13:
                return False, "IHDR is not 13 bytes"
            width, height = struct.unpack(">II", body[:8])
            if (width, height) != (WANT_W, WANT_H):
                return False, f"image is {width}x{height}, want 1024x1024"
        if ctype == b"IEND":
            saw_iend = True
            if end != len(data):
                return False, "trailing bytes after IEND"
            break
        pos = end
    if not saw_ihdr:
        return False, "no IHDR chunk"
    if not saw_iend:
        return False, "no IEND chunk"
    return True, f"valid PNG {WANT_W}x{WANT_H}, {len(data)} bytes"


def publish(src, out_dir):
    """Copy a validated entry.png into out_dir and verify the copy."""
    ok, note = check_png(src)
    if not ok:
        return fail(note)
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        return fail(f"cannot create {out_dir}: {exc}")
    dest = os.path.join(out_dir, NAME)
    try:
        with open(src, "rb") as fh:
            payload = fh.read()
        with open(dest, "wb") as fh:
            fh.write(payload)
    except OSError as exc:
        return fail(f"cannot write {dest}: {exc}")
    want = sha256_file(src)
    got = sha256_file(dest)
    if want != got:
        return fail(f"copy mismatch: {dest} sha256 {got} != {want}")
    print(f"ok: wrote {dest} ({len(payload)} bytes, sha256 {got})")
    return 0


def verify(path):
    ok, note = check_png(path)
    if not ok:
        return fail(note)
    print(f"ok: {path} {note}, sha256 {sha256_file(path)}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true",
                        help="re-check a published copy instead of writing")
    parser.add_argument("--src", default=None,
                        help="source entry.png (default: next to main.py)")
    parser.add_argument("--out-dir", default=None,
                        help="output directory (default: MAKEFUN_OUTPUT_DIR)")
    args = parser.parse_args(argv)
    here = os.path.dirname(os.path.abspath(__file__))
    src = args.src or os.path.join(here, NAME)
    if args.verify:
        target = args.src or os.path.join(
            args.out_dir or os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"),
            NAME)
        return verify(target)
    out_dir = args.out_dir or os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return publish(src, out_dir)


if __name__ == "__main__":
    raise SystemExit(main())

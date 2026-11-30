"""Entrypoint for the Cutest Cat Picture Showdown: place entry.png in the
output directory the grader reads from.

Standard library only. No network, no randomness: every run writes the
same bytes, so the two grading runs agree byte for byte.
"""

import os
import sys
from pathlib import Path

JPEG_MAGIC = b"\xff\xd8\xff"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024
SOURCE_NAME = "entry.png"


def image_size(blob: bytes) -> tuple:
    """Return (width, height) for a JPEG or PNG blob, else (0, 0)."""
    if blob.startswith(PNG_MAGIC):
        import struct
        w, h = struct.unpack(">II", blob[16:24])
        return w, h
    # JPEG: scan markers for a Start Of Frame segment.
    i = 2
    while i + 9 < len(blob):
        if blob[i] != 0xFF:
            i += 1
            continue
        marker = blob[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            h = (blob[i + 5] << 8) | blob[i + 6]
            w = (blob[i + 7] << 8) | blob[i + 8]
            return w, h
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        length = (blob[i + 2] << 8) | blob[i + 3]
        i += 2 + length
    return 0, 0


def load_entry() -> bytes:
    """Read the cat picture shipped beside this file and validate it."""
    path = Path(__file__).resolve().parent / SOURCE_NAME
    blob = path.read_bytes()
    if not (blob.startswith(JPEG_MAGIC) or blob.startswith(PNG_MAGIC)):
        raise SystemExit(f"{SOURCE_NAME}: not a PNG or JPEG file")
    if len(blob) > MAX_BYTES:
        raise SystemExit(f"{SOURCE_NAME}: {len(blob)} bytes, over the limit")
    w, h = image_size(blob)
    if (w, h) != (1024, 1024):
        raise SystemExit(f"{SOURCE_NAME}: {w}x{h}, expected 1024x1024")
    return blob


def main() -> int:
    blob = load_entry()
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / SOURCE_NAME
    target.write_bytes(blob)
    print(f"{SOURCE_NAME} ({len(blob)} bytes) -> {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

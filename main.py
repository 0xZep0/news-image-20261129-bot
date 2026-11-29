#!/usr/bin/env python3
"""Deliver the finished front page to the output directory.

The grading sandbox is a bare Python runtime: no Pillow, no fonts, no
way to draw anything. This script therefore renders nothing. It checks
that the pre-rendered picture stored next to it is a genuine PNG of
the right shape and size, then carries it over byte for byte into the
folder the harness reads. The picture itself is produced on a normal
machine by build_entry.py and committed next to this file.
"""

import os
import sys

SIGNATURE = bytes([0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A])
SIDE = 1024
BYTE_CAP = 1048576
BLOCK = 65536


def dimensions(path):
    """Read width and height from the PNG header, complaining loudly."""
    with open(path, "rb") as stream:
        opening = stream.read(24)
    if len(opening) < 24:
        raise ValueError("%s is too short to be a PNG" % path)
    if opening[:8] != SIGNATURE:
        raise ValueError("%s does not start with the PNG signature" % path)
    if opening[12:16] != b"IHDR":
        raise ValueError("%s has no IHDR chunk first" % path)
    width = int.from_bytes(opening[16:20], "big")
    height = int.from_bytes(opening[20:24], "big")
    return width, height


def carry(source, target):
    """Copy a file in blocks so every byte arrives untouched."""
    with open(source, "rb") as origin, open(target, "wb") as goal:
        while True:
            piece = origin.read(BLOCK)
            if not piece:
                break
            goal.write(piece)


def main():
    folder = os.path.dirname(os.path.abspath(__file__))
    picture = os.path.join(folder, "entry.png")
    width, height = dimensions(picture)
    if width != SIDE or height != SIDE:
        raise SystemExit(
            "entry.png measures %dx%d, but the page must be %dx%d"
            % (width, height, SIDE, SIDE)
        )
    total = os.path.getsize(picture)
    if total > BYTE_CAP:
        raise SystemExit(
            "entry.png is %d bytes, past the %d byte ceiling" % (total, BYTE_CAP)
        )
    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(target_dir, exist_ok=True)
    target = os.path.join(target_dir, "entry.png")
    carry(picture, target)
    print(
        "entry.png ready: %dx%d, %d bytes, written to %s"
        % (width, height, total, target)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

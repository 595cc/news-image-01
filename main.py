#!/usr/bin/env python3
"""Copy the shipped entry.png to the output directory (Python 3.13, stdlib only).

The picture is drawn by render.py (Pillow, run locally to re-render it).
The grader runs this program in a container with no network and no
third-party packages (python:3.13-slim, standard library only), so the
entrypoint only copies the verified image. The judge sees exactly the
bytes copied.

Run locally: mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""
import os
import shutil
import struct
import sys

W, H = 1024, 1024
MAX_BYTES = 1048576
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")


def picture_refusals(path):
    """Each gate limit the picture at path is past, one line each; none when within them."""
    out = []
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        out.append("picture cap: %s bytes is past the 1,048,576-byte cap" % f"{size:,}")
    with open(path, "rb") as f:
        head = f.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        out.append("picture: not a PNG file")
    else:
        w, h = struct.unpack(">II", head[16:24])
        if w > W or h > H:
            out.append("picture: %dx%d is past the 1024x1024 cap" % (w, h))
    return out


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(OUT, dest)
    for line in picture_refusals(dest):
        print(line, file=sys.stderr)
    return dest


if __name__ == "__main__":
    dest = main()
    print("wrote", dest, os.path.getsize(dest), "bytes")

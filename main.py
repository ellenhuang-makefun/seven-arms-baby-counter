#!/usr/bin/env python3
"""Seven Arms Run the Kitchen, the Eighth Serves the Baby.

Writes the entry picture to /output/entry.png. The picture is a whole
JPEG (1024x1024, under 1 MiB), which the gate accepts under that name.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.jpg")


def output_path():
    if os.path.isdir("/output") or os.access("/", os.W_OK):
        return "/output/entry.png"
    return os.path.join(HERE, "output", "entry.png")


MAX_BYTES = 1024 * 1024  # gate: at most 1 MiB


def jpeg_size(data):
    i = 2
    while i < len(data) - 9:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # start of frame
            height = int.from_bytes(data[i + 5 : i + 7], "big")
            width = int.from_bytes(data[i + 7 : i + 9], "big")
            return width, height
        i += 2 + int.from_bytes(data[i + 2 : i + 4], "big")
    raise ValueError("no JPEG frame header found")


def check_source():
    data = open(SOURCE, "rb").read()
    assert len(data) <= MAX_BYTES, "entry picture is over 1 MiB"
    assert data[:2] == b"\xff\xd8" and data[-2:] == b"\xff\xd9", "not a whole JPEG"
    assert jpeg_size(data) == (1024, 1024), "entry picture is not 1024x1024"
    return len(data)


def main():
    size = check_source()
    dest = output_path()
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    shutil.copyfile(SOURCE, dest)
    print(f"{dest} ({size} bytes)")


if __name__ == "__main__":
    sys.exit(main())

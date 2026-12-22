#!/usr/bin/env python3
"""Derive display variants of the artwork. Standard library only.

    tools/artwork.py

Reads the supplied originals, never changes them, and writes:
  artwork/logo-dark.png            OpenWAF logo recoloured for dark backgrounds
  artwork/cyber-aus-wg-badge.png   Working Group badge, 320 px, transparent outside the circle
"""
import struct
import zlib
from pathlib import Path

ART = Path(__file__).resolve().parent.parent / "artwork"
IVORY, LIGHT_TEAL = (255, 248, 232), (79, 209, 193)


def read_png(path):
    """Return width, height and rows of RGBA bytes (8-bit RGB or RGBA only)."""
    data, position, packed = path.read_bytes(), 8, b""
    while position < len(data):
        length = struct.unpack(">I", data[position:position + 4])[0]
        kind, body = data[position + 4:position + 8], data[position + 8:position + 8 + length]
        if kind == b"IHDR":
            width, height, depth, colour, _, _, interlace = struct.unpack(">IIBBBBB", body)
            if depth != 8 or colour not in (2, 6) or interlace:
                raise ValueError(f"{path.name}: unsupported PNG form")
        elif kind == b"IDAT":
            packed += body
        position += 12 + length
    size = 4 if colour == 6 else 3
    raw, stride, previous, rows = zlib.decompress(packed), width * size, bytearray(width * size), []
    for y in range(height):
        start = y * (stride + 1)
        method, line = raw[start], bytearray(raw[start + 1:start + 1 + stride])
        for x in range(stride):
            left = line[x - size] if x >= size else 0
            up = previous[x]
            corner = previous[x - size] if x >= size else 0
            if method == 1:
                line[x] = (line[x] + left) & 255
            elif method == 2:
                line[x] = (line[x] + up) & 255
            elif method == 3:
                line[x] = (line[x] + (left + up) // 2) & 255
            elif method == 4:
                guess = left + up - corner
                distances = (abs(guess - left), abs(guess - up), abs(guess - corner))
                line[x] = (line[x] + (left, up, corner)[distances.index(min(distances))]) & 255
        previous = line
        if size == 3:
            line = bytearray(b"".join(bytes(line[i:i + 3]) + b"\xff" for i in range(0, stride, 3)))
        rows.append(line)
    return width, height, rows


def write_png(path, width, height, rows):
    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
    raw = b"".join(b"\x00" + bytes(row) for row in rows)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def dark_logo():
    width, height, rows = read_png(ART / "logo.png")
    for row in rows:
        for x in range(0, width * 4, 4):
            green = row[x + 1]
            if green < 50:                  # navy
                row[x:x + 3] = bytes(IVORY)
            elif green < 120:               # dark teal
                row[x:x + 3] = bytes(LIGHT_TEAL)
    write_png(ART / "logo-dark.png", width, height, rows)


def badge(size=320):
    width, height, rows = read_png(ART / "cyber-aus-wg.png")
    inked = [(x, y) for y in range(0, height, 2) for x in range(0, width, 2)
             if min(rows[y][x * 4:x * 4 + 3]) < 235]
    xs, ys = [p[0] for p in inked], [p[1] for p in inked]
    centre_x, centre_y = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    radius = min(max(xs) - min(xs), max(ys) - min(ys)) / 2 - 1
    scale, output = 2 * radius / size, []
    for row_index in range(size):
        line = bytearray()
        for column in range(size):
            total, inside = [0, 0, 0], 0
            for sub_y in range(4):
                for sub_x in range(4):
                    x = centre_x - radius + (column + (sub_x + 0.5) / 4) * scale
                    y = centre_y - radius + (row_index + (sub_y + 0.5) / 4) * scale
                    if (x - centre_x) ** 2 + (y - centre_y) ** 2 <= radius ** 2:
                        pixel = rows[int(y)][int(x) * 4:int(x) * 4 + 3]
                        total = [t + p for t, p in zip(total, pixel)]
                        inside += 1
            line += bytes([t // inside for t in total] if inside else [0, 0, 0]) + bytes([inside * 255 // 16])
        output.append(line)
    write_png(ART / "cyber-aus-wg-badge.png", size, size, output)


if __name__ == "__main__":
    dark_logo()
    badge()

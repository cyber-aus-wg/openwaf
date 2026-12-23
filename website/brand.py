#!/usr/bin/env python3
"""Derive the web copies of the approved artwork into docs/assets/brand/.

Run after the originals in artwork/ change: website/brand.py, then website/build.py.
Standard library only; reuses the PNG reader in tools/artwork.py.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from artwork import read_png, write_png  # noqa: E402

OUT = ROOT / "docs/assets/brand"


def bounds(width, height, rows):
    ys = [y for y in range(height) if any(rows[y][x * 4 + 3] > 16 for x in range(width))]
    xs = [x for x in range(width) if any(rows[y][x * 4 + 3] > 16 for y in ys)]
    return xs[0], ys[0], xs[-1] + 1, ys[-1] + 1


def mark_bottom(width, height, rows):
    """First fully transparent row after the mark: where the wordmark gap starts."""
    x0, y0, x1, y1 = bounds(width, height, rows)
    for y in range(y0, y1):
        if not any(rows[y][x * 4 + 3] > 16 for x in range(x0, x1)):
            return y
    raise ValueError("no gap between mark and wordmark")


def resize(rows, crop, target_width, target_height):
    """Area average with premultiplied alpha."""
    x0, y0, x1, y1 = crop
    sx, sy, output = (x1 - x0) / target_width, (y1 - y0) / target_height, []
    for j in range(target_height):
        line = bytearray()
        for i in range(target_width):
            r = g = b = a = n = 0
            for y in range(int(y0 + j * sy), max(int(y0 + j * sy) + 1, int(y0 + (j + 1) * sy))):
                row = rows[y]
                for x in range(int(x0 + i * sx), max(int(x0 + i * sx) + 1, int(x0 + (i + 1) * sx))):
                    pr, pg, pb, pa = row[x * 4:x * 4 + 4]
                    r, g, b, a, n = r + pr * pa, g + pg * pa, b + pb * pa, a + pa, n + 1
            line += bytes([r // a, g // a, b // a] if a else [0, 0, 0]) + bytes([a // n])
        output.append(line)
    return output


def save(name, source, height, crop=None, square=False):
    width, full, rows = source
    crop = crop or bounds(width, full, rows)
    wide, high = crop[2] - crop[0], crop[3] - crop[1]
    target = round(wide * height / high)
    scaled = resize(rows, crop, target, height)
    if square:                                        # centre on a transparent square
        side = max(target, height)
        left, top = (side - target) // 2, (side - height) // 2
        blank = bytearray(side * 4)
        canvas = [bytearray(blank) for _ in range(side)]
        for j, line in enumerate(scaled):
            canvas[top + j][left * 4:(left + target) * 4] = line
        scaled, target, height = canvas, side, side
    write_png(OUT / name, target, height, scaled)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    logo = read_png(ROOT / "artwork/logo.png")
    save("openwaf-logo.png", logo, 240)
    x0, y0, x1, _ = bounds(*logo)
    mark = (x0, y0, x1, mark_bottom(*logo))
    save("openwaf-mark.png", logo, 160, crop=mark)
    for size in (16, 32, 180):
        ratio = (mark[2] - mark[0]) / (mark[3] - mark[1])
        save(f"openwaf-icon-{size}.png", logo, round(size / max(ratio, 1)), crop=mark, square=True)
    save("cyberaus-logo.png", read_png(ROOT / "artwork/cyber-aus-wg-badge.png"), 320)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Make a 2560x1280 BMP with 20-pixel cell guides and coordinate rulers."""
import argparse
import struct
from pathlib import Path

WIDTH, HEIGHT, CELL = 2560, 1280, 20
FONT = {
    '0': ('01110', '10001', '10011', '10101', '11001', '10001', '01110'),
    '1': ('00100', '01100', '00100', '00100', '00100', '00100', '01110'),
    '2': ('01110', '10001', '00001', '00010', '00100', '01000', '11111'),
    '3': ('11110', '00001', '00001', '01110', '00001', '00001', '11110'),
    '4': ('00010', '00110', '01010', '10010', '11111', '00010', '00010'),
    '5': ('11111', '10000', '10000', '11110', '00001', '00001', '11110'),
    '6': ('00111', '01000', '10000', '11110', '10001', '10001', '01110'),
    '7': ('11111', '00001', '00010', '00100', '01000', '01000', '01000'),
    '8': ('01110', '10001', '10001', '01110', '10001', '10001', '01110'),
    '9': ('01110', '10001', '10001', '01111', '00001', '00010', '11100'),
}


def create_template(path: Path) -> None:
    if path.exists():
        raise FileExistsError(f'Will not replace an existing file: {path}')
    pixels = bytearray(WIDTH * HEIGHT * 3)

    def dot(x: int, y: int, gray: int) -> None:
        if 0 <= x < WIDTH and 0 <= y < HEIGHT:
            i = ((HEIGHT - 1 - y) * WIDTH + x) * 3
            pixels[i:i + 3] = bytes((gray, gray, gray))

    for x in range(0, WIDTH, CELL):
        shade = 68 if x % (16 * CELL) == 0 else 34
        for y in range(HEIGHT):
            dot(x, y, shade)
    for y in range(0, HEIGHT, CELL):
        shade = 68 if y % (8 * CELL) == 0 else 34
        for x in range(WIDTH):
            dot(x, y, shade)
    for y in range(HEIGHT):
        dot(WIDTH - 1, y, 68)
    for x in range(WIDTH):
        dot(x, HEIGHT - 1, 68)

    def label(text: str, x: int, y: int) -> None:
        for char in text:
            for row, pattern in enumerate(FONT[char]):
                for col, bit in enumerate(pattern):
                    if bit == '1':
                        for dy in range(2):
                            for dx in range(2):
                                dot(x + 2 * col + dx, y + 2 * row + dy, 190)
            x += 12

    for delay in list(range(0, 128, 16)) + [127]:
        text = str(delay)
        center = delay * CELL + CELL // 2
        span = len(text) * 12 - 2
        x = max(0, min(center - span // 2, WIDTH - span))
        label(text, x, HEIGHT - 17)
    for vref in list(range(0, 64, 8)) + [63]:
        top_row = 63 - vref
        label(str(vref), 3, top_row * CELL + CELL // 2 - 7)

    file_size = 54 + len(pixels)
    header = b'BM' + struct.pack('<IHHI', file_size, 0, 0, 54)
    dib = struct.pack('<IiiHHIIiiII', 40, WIDTH, HEIGHT, 1, 24, 0,
                      len(pixels), 2835, 2835, 0, 0)
    path.write_bytes(header + dib + pixels)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    create_template(args.output)
    print(f'Created {args.output} ({WIDTH}x{HEIGHT}, {CELL} pixels per cell)')

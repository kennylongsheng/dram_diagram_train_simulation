#!/usr/bin/env python3
"""Fill and remap one eye-diagram BMP to 128x64, replacing that file on success."""
import argparse
import os
import stat
import struct
import sys
import tempfile
from collections import deque
from pathlib import Path

COLS, ROWS = 128, 64
BLACK, GREEN = b'\x00\x00\x00', b'\x00\xff\x00'


def prepare_eye(path: Path) -> tuple[int, int]:
    if path.is_symlink():
        raise ValueError('Symbolic links are not supported')
    original_stat = path.stat()
    data = path.read_bytes()
    if len(data) < 54 or data[:2] != b'BM':
        raise ValueError('Expected a BMP file')
    offset = struct.unpack_from('<I', data, 10)[0]
    dib_size = struct.unpack_from('<I', data, 14)[0]
    width, signed_height = struct.unpack_from('<ii', data, 18)
    planes, depth = struct.unpack_from('<HH', data, 26)
    compression = struct.unpack_from('<I', data, 30)[0]
    height = abs(signed_height)
    if (width <= 0 or signed_height == 0 or planes != 1 or depth not in (24, 32)
            or compression not in (0, 3) or dib_size < 40):
        raise ValueError('Expected an uncompressed 24-bit or 32-bit BMP')
    if width % COLS or height % ROWS:
        raise ValueError('BMP dimensions must be multiples of 128 x 64')
    if compression == 3:
        if struct.unpack_from('<III', data, 54) != (0x00FF0000, 0x0000FF00, 0x000000FF):
            raise ValueError('Unsupported BMP channel masks')
    stride = ((width * depth + 31) // 32) * 4
    if offset < 14 + dib_size or offset + stride * height > len(data):
        raise ValueError('Truncated or malformed BMP')

    tile_w, tile_h = width // COLS, height // ROWS
    counts = [0] * (COLS * ROWS)  # top image row corresponds to Vref 63
    green_pixels = []
    for y in range(height):
        row = offset + (y if signed_height < 0 else height - 1 - y) * stride
        for x in range(width):
            i = row + x * (depth // 8)
            blue, green, red = data[i:i + 3]
            if (blue, green, red) == (0, 255, 0):
                counts[(y // tile_h) * COLS + x // tile_w] += 1
                green_pixels.append((x, y))
            elif (blue, green, red) != (0, 0, 0):
                if green >= 100 and green >= max(red, blue) + 50:
                    counts[(y // tile_h) * COLS + x // tile_w] += 1
                    green_pixels.append((x, y))
                elif width == COLS and height == ROWS:
                    raise ValueError('Grid-sized BMP must contain only pure black/green')

    if width == COLS and height == ROWS:
        return sum(count > 0 for count in counts), 1  # already one pixel per cell
    if not green_pixels:
        raise ValueError('No green drawing found')
    min_x = min(x for x, _ in green_pixels)
    max_x = max(x for x, _ in green_pixels)
    min_y = min(y for _, y in green_pixels)
    max_y = max(y for _, y in green_pixels)
    if min_x == 0 or min_y == 0 or max_x == width - 1 or max_y == height - 1:
        raise ValueError('Green drawing touches image edge; exterior is ambiguous')
    left, top = min_x - 1, min_y - 1
    crop_w, crop_h = max_x - min_x + 3, max_y - min_y + 3
    wall = bytearray(crop_w * crop_h)
    for x, y in green_pixels:
        wall[(y - top) * crop_w + (x - left)] = 1

    exterior = bytearray(crop_w * crop_h)
    queue = deque()

    def enqueue(x: int, y: int) -> None:
        i = y * crop_w + x
        if not wall[i] and not exterior[i]:
            exterior[i] = 1
            queue.append(i)

    for x in range(crop_w):
        enqueue(x, 0)
        enqueue(x, crop_h - 1)
    for y in range(crop_h):
        enqueue(0, y)
        enqueue(crop_w - 1, y)
    while queue:
        i = queue.popleft()
        y, x = divmod(i, crop_w)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                nx, ny = x + dx, y + dy
                if 0 <= nx < crop_w and 0 <= ny < crop_h:
                    enqueue(nx, ny)

    enclosed = 0
    for y in range(crop_h):
        for x in range(crop_w):
            i = y * crop_w + x
            if not wall[i] and not exterior[i]:
                counts[((top + y) // tile_h) * COLS + (left + x) // tile_w] += 1
                enclosed += 1
    if enclosed < 4 and len(green_pixels) * 2 < crop_w * crop_h:
        raise ValueError('No reliable closed or filled green region found')

    area = tile_w * tile_h
    pass_cells = [count * 2 >= area for count in counts]
    pixels = bytearray()
    for bottom_y in range(ROWS):
        top_y = ROWS - 1 - bottom_y
        for x in range(COLS):
            pixels += GREEN if pass_cells[top_y * COLS + x] else BLACK
    header = b'BM' + struct.pack('<IHHI', 54 + len(pixels), 0, 0, 54)
    dib = struct.pack('<IiiHHIIiiII', 40, COLS, ROWS, 1, 24, 0,
                      len(pixels), 2835, 2835, 0, 0)
    output = header + dib + pixels

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(mode='wb', prefix=f'.{path.stem}.', suffix='.tmp',
                                         dir=path.parent, delete=False) as temp:
            temp_path = Path(temp.name)
            temp.write(output)
            temp.flush()
            os.fsync(temp.fileno())
        os.chmod(temp_path, stat.S_IMODE(original_stat.st_mode))
        current = path.stat()
        if (current.st_ino, current.st_size, current.st_mtime_ns) != (
                original_stat.st_ino, original_stat.st_size, original_stat.st_mtime_ns):
            raise ValueError('Input changed while processing; not overwriting it')
        os.replace(temp_path, path)
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)
    return sum(pass_cells), tile_w * tile_h


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bmp', type=Path, help='BMP to fill/downsample and overwrite')
    args = parser.parse_args()
    try:
        count, tile_area = prepare_eye(args.bmp)
    except (OSError, ValueError, struct.error) as exc:
        print(f'Cannot prepare BMP: {exc}', file=sys.stderr)
        return 1
    print(f'{args.bmp}: {count} green cells / 8192; '
          f'{"already grid-sized" if tile_area == 1 else "filled/remapped to 128x64"}')
    return 0


if __name__ == '__main__':
    sys.exit(main())

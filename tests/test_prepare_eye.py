import os
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'tools' / 'prepare_eye.py'
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)


def fixture(path, color_at, width=256, height=128, depth=32, topdown=True):
    stride = ((width * depth + 31) // 32) * 4
    rows = []
    for stored_y in range(height):
        y = stored_y if topdown else height - stored_y - 1
        row = bytearray()
        for x in range(width):
            rgb = color_at(x, y)
            row.extend(bytes((rgb[2], rgb[1], rgb[0])))
            if depth == 32:
                row.append(255)
        row.extend(b'\0' * (stride - len(row)))
        rows.append(row)
    pixels = b''.join(rows)
    header = b'BM' + struct.pack('<IHHI', 54 + len(pixels), 0, 0, 54)
    dib = struct.pack('<IiiHHIIiiII', 40, width, -height if topdown else height,
                      1, depth, 0, len(pixels), 2835, 2835, 0, 0)
    path.write_bytes(header + dib + pixels)


def pixel(data, x, top_y):
    offset = struct.unpack_from('<I', data, 10)[0]
    width, height = struct.unpack_from('<ii', data, 18)
    depth = struct.unpack_from('<H', data, 28)[0]
    stride = ((width * depth + 31) // 32) * 4
    row = top_y if height < 0 else height - 1 - top_y
    i = offset + row * stride + x * (depth // 8)
    return tuple(data[i:i + 3][::-1])


def outlined(x, y, gap=False):
    edge = ((y == 20 or y == 59) and 40 <= x <= 79) or (
        (x == 40 or x == 79) and 20 <= y <= 59)
    if gap and x == 55 and y == 20:
        edge = False
    return GREEN if edge else BLACK


class PrepareEyeTest(unittest.TestCase):
    def temp(self):
        return tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR'))

    def run_tool(self, path):
        return subprocess.run([sys.executable, str(SCRIPT), str(path)],
                              capture_output=True, text=True)

    def test_closed_outline_fills_downsamples_and_overwrites_same_name(self):
        with self.temp() as temp:
            path = Path(temp) / 'outline.bmp'
            fixture(path, outlined)
            result = self.run_tool(path)
            self.assertEqual(result.returncode, 0, result.stderr)
            data = path.read_bytes()
            self.assertEqual(struct.unpack_from('<iiH', data, 18)[:2], (128, 64))
            self.assertEqual(struct.unpack_from('<H', data, 28)[0], 24)
            self.assertEqual(pixel(data, 30, 20), GREEN)  # filled center, Vref 43
            self.assertEqual(pixel(data, 0, 0), BLACK)
            self.assertEqual(pixel(data, 30, 50), BLACK)  # below pass region
            self.assertEqual(list(Path(temp).iterdir()), [path])

    def test_already_filled_shape_downsamples(self):
        with self.temp() as temp:
            path = Path(temp) / 'filled.bmp'
            fixture(path, lambda x, y: GREEN if 80 <= x < 160 and 30 <= y < 70 else BLACK,
                    depth=24, topdown=False)
            result = self.run_tool(path)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(pixel(path.read_bytes(), 60, 25), GREEN)
            self.assertEqual(pixel(path.read_bytes(), 60, 50), BLACK)

    def test_open_outline_refused_without_changing_input(self):
        with self.temp() as temp:
            path = Path(temp) / 'open.bmp'
            fixture(path, lambda x, y: outlined(x, y, gap=True))
            before = path.read_bytes()
            result = self.run_tool(path)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(list(Path(temp).iterdir()), [path])

    def test_non_divisible_dimensions_refused_without_changing_input(self):
        with self.temp() as temp:
            path = Path(temp) / 'wrong_size.bmp'
            fixture(path, lambda x, y: GREEN if 80 <= x < 160 and 30 <= y < 70 else BLACK,
                    width=255)
            before = path.read_bytes()
            self.assertNotEqual(self.run_tool(path).returncode, 0)
            self.assertEqual(path.read_bytes(), before)

    def test_second_run_is_an_unmodified_noop(self):
        with self.temp() as temp:
            path = Path(temp) / 'outline.bmp'
            fixture(path, outlined)
            first = self.run_tool(path)
            self.assertEqual(first.returncode, 0, first.stderr)
            before = path.read_bytes()
            second = self.run_tool(path)
            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertEqual(path.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()

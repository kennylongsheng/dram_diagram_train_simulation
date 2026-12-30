import os
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / 'eye_diagrams' / 'zz_custom_eye_template_2026Dec30.bmp'
GENERATOR = ROOT / 'tools' / 'create_eye_template.py'


def rgb(data, x, top_y):
    offset = struct.unpack_from('<I', data, 10)[0]
    width, signed_height = struct.unpack_from('<ii', data, 18)
    bits = struct.unpack_from('<H', data, 28)[0]
    stride = ((width * bits + 31) // 32) * 4
    row = top_y if signed_height < 0 else signed_height - 1 - top_y
    pos = offset + row * stride + x * bits // 8
    return tuple(data[pos:pos + 3][::-1])


def has_bright_label(data, x0, y0, x1, y1):
    return any(min(rgb(data, x, y)) >= 150 for y in range(y0, y1)
               for x in range(x0, x1))


class TemplateAxesTest(unittest.TestCase):
    def test_template_has_20_pixel_guides_and_axis_numbers(self):
        data = TEMPLATE.read_bytes()
        self.assertEqual(struct.unpack_from('<iiH', data, 18)[:2], (2560, 1280))
        self.assertEqual(struct.unpack_from('<H', data, 28)[0], 24)
        self.assertEqual(rgb(data, 50, 101), (0, 0, 0))
        self.assertEqual(rgb(data, 20, 101), (34, 34, 34))
        self.assertEqual(rgb(data, 51, 100), (34, 34, 34))
        self.assertEqual(rgb(data, 320, 101), (68, 68, 68))
        self.assertEqual(rgb(data, 51, 160), (68, 68, 68))
        self.assertTrue(has_bright_label(data, 3, 3, 28, 18), 'Vref 63 near top left')
        self.assertTrue(has_bright_label(data, 3, 1262, 28, 1278), 'Vref 0 near bottom left')
        self.assertTrue(has_bright_label(data, 2530, 1262, 2560, 1278), 'delay 127 bottom right')
        self.assertEqual(rgb(data, 2552, 1274), (190, 190, 190), 'final digit must not be clipped')
        self.assertTrue(has_bright_label(data, 320, 1262, 350, 1278), 'delay 16 at bottom')
        self.assertNotIn(b'\x00\xff\x00', data[54:], 'guides must never be green')

    def test_preparer_ignores_gray_guides_and_fills_green_contour(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as temp:
            path = Path(temp) / 'drawn.bmp'
            data = bytearray(TEMPLATE.read_bytes())
            def green(x, y):
                i = 54 + ((1280 - 1 - y) * 2560 + x) * 3
                data[i:i + 3] = b'\x00\xff\x00'
            for x in range(800, 1200):
                green(x, 400)
                green(x, 599)
            for y in range(400, 600):
                green(800, y)
                green(1199, y)
            path.write_bytes(data)
            result = subprocess.run([sys.executable, str(ROOT / 'tools' / 'prepare_eye.py'),
                                     str(path)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            converted = path.read_bytes()
            self.assertEqual(struct.unpack_from('<ii', converted, 18), (128, 64))
            self.assertEqual(rgb(converted, 50, 25), (0, 255, 0))
            self.assertEqual(rgb(converted, 10, 25), (0, 0, 0))

    def test_generator_reproduces_the_template_exactly(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as temp:
            output = Path(temp) / 'template.bmp'
            result = subprocess.run([sys.executable, str(GENERATOR), str(output)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(output.read_bytes(), TEMPLATE.read_bytes())


if __name__ == '__main__':
    unittest.main()

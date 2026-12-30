#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
tmp=$(mktemp -d "${TMPDIR:?}/black-green.XXXXXX")
trap 'rm -rf "$tmp"' EXIT
example=$(/usr/bin/python3 "$root/tests/bmp_index.py" "$root/eye_diagrams" synthetic_eye_A_2026Dec30.bmp)
template=$(/usr/bin/python3 "$root/tests/bmp_index.py" "$root/eye_diagrams" zz_custom_eye_template_2026Dec30.bmp)
(cd "$root" && SDL_VIDEODRIVER=dummy ./bin/grid_window --snapshot "$tmp/example.png" --index "$example")
(cd "$root" && SDL_VIDEODRIVER=dummy ./bin/grid_window --snapshot "$tmp/template.png" --index "$template")
/usr/bin/sips -s format bmp "$tmp/example.png" --out "$tmp/example.bmp" >/dev/null
/usr/bin/sips -s format bmp "$tmp/template.png" --out "$tmp/template.bmp" >/dev/null
/usr/bin/python3 - "$root" "$tmp/example.bmp" "$tmp/template.bmp" <<'PY'
import struct, sys
from pathlib import Path
root, sample_image, template_image = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
folder = root / 'eye_diagrams'

def bmp(path):
    data = path.read_bytes()
    assert data[:2] == b'BM'
    offset = struct.unpack_from('<I', data, 10)[0]
    w, h = struct.unpack_from('<ii', data, 18)
    depth = struct.unpack_from('<H', data, 28)[0]
    return data, offset, w, h, depth

def rgb(path, x, y):
    data, offset, w, signed_h, depth = bmp(path)
    stride = ((w * depth + 31) // 32) * 4
    row = y if signed_h < 0 else signed_h - 1 - y
    start = offset + row * stride + x * (depth // 8)
    return tuple(data[start:start + 3][::-1])

template = folder / 'zz_custom_eye_template_2026Dec30.bmp'
data, offset, width, height, depth = bmp(template)
assert (width, height, depth) == (2560, 1280, 24)
assert set(data[offset:]) == {0, 34, 68, 190}, 'template guides must be grayscale only'
for name in ('synthetic_eye_A_2026Dec30.bmp', 'synthetic_eye_B_2026Dec30.bmp'):
    data, offset, width, height, depth = bmp(folder / name)
    assert (width, height, depth) == (128, 64, 24)
    colors = {data[i:i + 3] for i in range(offset, len(data), 3)}
    assert colors == {b'\x00\x00\x00', b'\x00\xff\x00'}, (name, colors)
assert rgb(sample_image, 10, 100) == (0, 0, 0), 'window background must be black'
assert rgb(sample_image, 776, 416) == (0, 255, 0), 'example pass region must be green'
assert rgb(template_image, 776, 416) == (0, 0, 0), 'template in window must be black'
print('pure-black window/normalized template and green-pass examples passed')
PY

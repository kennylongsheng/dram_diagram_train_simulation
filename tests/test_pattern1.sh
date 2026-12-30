#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
tmp=$(mktemp -d "${TMPDIR:?}/pattern1-check.XXXXXX")
trap 'rm -rf "$tmp"' EXIT
index=$(/usr/bin/python3 "$root/tests/bmp_index.py" "$root/eye_diagrams" Pattern1.bmp)
(cd "$root" && SDL_VIDEODRIVER=dummy ./bin/grid_window --snapshot "$tmp/plot.png" --index "$index")
/usr/bin/sips -s format bmp "$tmp/plot.png" --out "$tmp/plot.bmp" >/dev/null
/usr/bin/python3 - "$root/eye_diagrams/Pattern1.bmp" "$tmp/plot.bmp" <<'PY'
import struct, sys
from pathlib import Path

def rgb(path, x, y):
    data = Path(path).read_bytes()
    offset = struct.unpack_from('<I', data, 10)[0]
    w, h = struct.unpack_from('<ii', data, 18)
    depth = struct.unpack_from('<H', data, 28)[0]
    stride = ((w * depth + 31) // 32) * 4
    row = y if h < 0 else h - 1 - y
    pos = offset + row * stride + x * (depth // 8)
    return tuple(data[pos:pos + 3][::-1])

source, shown = sys.argv[1:]
src = Path(source).read_bytes()
plot = Path(shown).read_bytes()
assert struct.unpack_from('<ii', src, 18) == (128, 64)
assert struct.unpack_from('<H', src, 28)[0] == 24
plot_w, plot_h = struct.unpack_from('<ii', plot, 18)
assert (plot_w, abs(plot_h)) == (1500, 820)
assert rgb(source, 50, 18) == (0, 255, 0)  # top row 18 = Vref 45
assert rgb(source, 10, 10) == (0, 0, 0)
count = 0
for row in range(64):
    for delay in range(128):
        expected = rgb(source, delay, row)
        assert expected in ((0, 0, 0), (0, 255, 0))
        if expected == (0, 255, 0):
            count += 1
        # Check well inside each cell, away from grid lines.
        x = round(70 + (delay + 0.5) * (1400 / 128))
        y = round(50 + (row + 0.5) * (720 / 64))
        actual = rgb(shown, x, y)
        assert actual == expected, (delay, 63 - row, expected, actual)
assert 0 < count < 8192
print(f'Pattern1: {count} green cells; all 8192 cell centers align with the grid')
PY

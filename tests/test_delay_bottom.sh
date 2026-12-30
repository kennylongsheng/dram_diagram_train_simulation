#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
tmp=$(mktemp -d "${TMPDIR:?}/delay-ruler.XXXXXX")
trap 'rm -rf "$tmp"' EXIT
index=$(/usr/bin/python3 "$root/tests/bmp_index.py" "$root/eye_diagrams" zz_custom_eye_template_2026Dec30.bmp)
(cd "$root" && SDL_VIDEODRIVER=dummy ./bin/grid_window --snapshot "$tmp/window.png" --index "$index")
/usr/bin/sips -s format bmp "$tmp/window.png" --out "$tmp/window.bmp" >/dev/null
/usr/bin/python3 - "$tmp/window.bmp" <<'PY'
import struct, sys
from pathlib import Path
buf = Path(sys.argv[1]).read_bytes()
off = struct.unpack_from('<I', buf, 10)[0]
w, h = struct.unpack_from('<ii', buf, 18)
bits = struct.unpack_from('<H', buf, 28)[0]
stride = ((w * bits + 31) // 32) * 4

def bright(x, y):
    row = y if h < 0 else h - 1 - y
    i = off + row * stride + x * bits // 8
    return min(buf[i:i + 3]) >= 210

assert not any(bright(x, y) for y in range(31, 41) for x in range(70, 1170)), 'delay labels still above grid'
assert any(bright(x, y) for y in range(777, 786) for x in range(70, 1170)), 'delay labels missing below grid'
print('delay indicators appear below, not above, the grid')
PY

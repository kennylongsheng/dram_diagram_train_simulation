#!/bin/sh
set -eu
app=${1:?provide binary}
dir=$(mktemp -d "${TMPDIR:-/tmp}/grid-window.XXXXXX")
trap 'rm -rf "$dir"' EXIT
SDL_VIDEODRIVER=dummy "$app" --snapshot "$dir/grid.png"
/usr/bin/sips -g pixelWidth -g pixelHeight "$dir/grid.png" | /usr/bin/python3 -c 'import sys; x=sys.stdin.read(); assert "pixelWidth: 1500" in x and "pixelHeight: 820" in x, x'
/usr/bin/sips -s format bmp "$dir/grid.png" --out "$dir/grid.bmp" >/dev/null
/usr/bin/python3 - "$dir/grid.bmp" <<'PY'
import struct, sys
buf = open(sys.argv[1], 'rb').read()
offset = struct.unpack_from('<I', buf, 10)[0]
w, signed_h = struct.unpack_from('<ii', buf, 18)
h = abs(signed_h)
bits = struct.unpack_from('<H', buf, 28)[0]
stride = ((w * bits + 31) // 32) * 4
def rgb(x, y):
    row = y if signed_h < 0 else h - 1 - y
    start = offset + row * stride + x * bits // 8
    return tuple(buf[start:start + 3][::-1])
# Grid line differs from the black cell center; cells and outer canvas share black.
assert rgb(80, 100) != rgb(85, 100), (rgb(80, 100), rgb(85, 100))
assert rgb(85, 100) == rgb(10, 100), (rgb(85, 100), rgb(10, 100))
# Both endpoints must be bounded: first and last vertical, first and last horizontal.
assert rgb(70, 200) != rgb(10, 200)
assert rgb(1470, 200) != rgb(10, 200)
assert rgb(400, 50) != rgb(400, 30)
assert rgb(400, 770) != rgb(400, 790)
print('grid snapshot pixels passed')
PY

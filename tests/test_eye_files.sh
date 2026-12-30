#!/bin/sh
set -eu
app=$(CDPATH= cd -- "$(dirname "$1")" && pwd)/$(basename "$1")
root=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
tmp=$(mktemp -d "${TMPDIR:?}/eye-files.XXXXXX")
trap 'rm -rf "$tmp"' EXIT
first=$(/usr/bin/python3 "$root/tests/bmp_index.py" "$root/eye_diagrams" synthetic_eye_A_2026Dec30.bmp)
second=$(/usr/bin/python3 "$root/tests/bmp_index.py" "$root/eye_diagrams" synthetic_eye_B_2026Dec30.bmp)
count=$(/usr/bin/python3 "$root/tests/bmp_index.py" "$root/eye_diagrams" --count)
(cd "$root" && SDL_VIDEODRIVER=dummy "$app" --snapshot "$tmp/a.png" --index "$first")
(cd "$root" && SDL_VIDEODRIVER=dummy "$app" --snapshot "$tmp/b.png" --index "$second")
(cd "$tmp" && SDL_VIDEODRIVER=dummy "$app" --snapshot "$tmp/empty.png")
if (cd "$root" && SDL_VIDEODRIVER=dummy "$app" --snapshot "$tmp/invalid.png" --index "$count") >/dev/null 2>&1; then
    echo 'Expected out-of-range BMP index to fail' >&2
    exit 1
fi
/usr/bin/sips -s format bmp "$tmp/a.png" --out "$tmp/a.bmp" >/dev/null
/usr/bin/sips -s format bmp "$tmp/b.png" --out "$tmp/b.bmp" >/dev/null
/usr/bin/python3 - "$tmp/a.bmp" "$tmp/b.bmp" <<'PY'
import struct, sys

def pixel(path, x, y):
    buf = open(path, 'rb').read()
    offset = struct.unpack_from('<I', buf, 10)[0]
    w, signed_h = struct.unpack_from('<ii', buf, 18)
    bits = struct.unpack_from('<H', buf, 28)[0]
    stride = ((w * bits + 31) // 32) * 4
    row = y if signed_h < 0 else abs(signed_h) - 1 - y
    start = offset + row * stride + x * bits // 8
    return tuple(buf[start:start + 3][::-1])

# At delay 64, Vref 32: A passes while B fails. At delay 43, Vref 21:
# B's colored cell is below the midline because Vref increases upward.
a, b = sys.argv[1:]
assert pixel(a, 776, 416)[1] > 170, pixel(a, 776, 416)
assert pixel(b, 776, 416)[1] < 100, pixel(b, 776, 416)
assert pixel(b, 546, 528)[1] > 170, pixel(b, 546, 528)
assert pixel(b, 546, 280)[1] < 120, pixel(b, 546, 280)
print('BMP switching and Vref orientation passed')
PY

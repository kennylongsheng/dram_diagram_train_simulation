#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
out=$(mktemp "${TMPDIR:?}/launcher-grid.XXXXXX.png")
log=$(mktemp "${TMPDIR:?}/launcher-error.XXXXXX")
trap 'rm -f "$out" "$log"' EXIT
(cd / && sh "$root/run_mac.sh" --snapshot "$out")
/usr/bin/sips -g pixelWidth -g pixelHeight "$out" | /usr/bin/python3 -c 'import sys; x=sys.stdin.read(); assert "pixelWidth: 1500" in x and "pixelHeight: 820" in x, x'
bash -n "$root/run_windows.bash"
if (cd / && env -u MSYSTEM bash "$root/run_windows.bash" --snapshot "$out") >"$log" 2>&1; then
    echo 'Windows launcher unexpectedly ran outside MSYS2 UCRT64' >&2
    exit 1
fi
/usr/bin/grep -q 'MSYS2 UCRT64' "$log"
echo 'launcher checks passed'

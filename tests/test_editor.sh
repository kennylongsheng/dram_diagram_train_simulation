#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
tmp=$(mktemp -d "${TMPDIR:?}/grid-editor.XXXXXX")
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/eye_diagrams"
cp "$root/eye_diagrams/zz_custom_eye_template_2026Dec30.bmp" "$tmp/eye_diagrams/A.bmp"
cp "$root/eye_diagrams/synthetic_eye_A_2026Dec30.bmp" "$tmp/eye_diagrams/B.bmp"
cp "$tmp/eye_diagrams/B.bmp" "$tmp/pristine_B.bmp"
clang -std=c11 -Wall -Wextra -Werror -F"$root/.deps" \
    "$root/tests/editor_harness.c" -framework SDL3 \
    -Wl,-rpath,"$root/.deps" -o "$tmp/editor_harness"
(cd "$tmp" && SDL_VIDEODRIVER=dummy "$tmp/editor_harness")
clang -std=c11 -Wall -Wextra -Werror -F"$root/.deps" \
    "$root/tests/editor_event_loop.c" -framework SDL3 \
    -Wl,-rpath,"$root/.deps" -o "$tmp/editor_event_loop"
(cd "$tmp" && SDL_VIDEODRIVER=dummy "$tmp/editor_event_loop")
cmp "$tmp/eye_diagrams/B.bmp" "$tmp/pristine_B.bmp"

#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p .deps
if [ -f .deps/SDL3.framework/SDL3 ]; then exit 0; fi
scratch=$(mktemp -d "$PWD/.deps/.download.XXXXXX")
mounted=0
cleanup() {
    if [ "$mounted" = 1 ]; then hdiutil detach "$scratch/mount" >/dev/null; fi
    rm -rf "$scratch"
}
trap cleanup EXIT
curl -fL --retry 3 -o "$scratch/SDL3.dmg" 'https://github.com/libsdl-org/SDL/releases/download/release-3.4.22/SDL3-3.4.22.dmg'
printf '%s  %s\n' '9f5e89a9280b25ed82fc74f647d56fc75e5aac10da3e79851db43c9725365231' "$scratch/SDL3.dmg" | shasum -a 256 -c -
hdiutil attach -readonly -nobrowse -mountpoint "$scratch/mount" "$scratch/SDL3.dmg" >/dev/null
mounted=1
cp -R "$scratch/mount/SDL3.xcframework/macos-arm64_x86_64/SDL3.framework" .deps/

#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

if [[ ${MSYSTEM:-} != UCRT64 ]]; then
    printf 'Run this from the MSYS2 UCRT64 terminal, not Git Bash or PowerShell.\n' >&2
    printf 'Install MSYS2 first if it is not available.\n' >&2
    exit 1
fi

if [[ ! -x /ucrt64/bin/gcc || ! -f /ucrt64/include/SDL3/SDL.h ||
      ! -f /ucrt64/lib/libSDL3.dll.a || ! -f /ucrt64/bin/SDL3.dll ]]; then
    printf 'GCC and SDL3 are needed. Install with pacman? [y/N] ' >&2
    read -r answer
    if [[ ! $answer =~ ^[Yy]$ ]]; then
        printf 'Nothing installed. Run: pacman -S --needed mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-sdl3\n' >&2
        exit 1
    fi
    pacman -S --needed mingw-w64-ucrt-x86_64-gcc mingw-w64-ucrt-x86_64-sdl3
fi

mkdir -p bin
/ucrt64/bin/gcc -std=c11 -Wall -Wextra -Werror -I/ucrt64/include \
    src/grid_window.c -L/ucrt64/lib -lSDL3 -o bin/grid_window.exe
exec ./bin/grid_window.exe "$@"

# DRAM training simulation

A resizable 2D grid window with a pure-black canvas. X is delay tap 0–127 (128 columns). Y is Vref code 0–63 (64 rows, increasing upward). Every cell stands for one delay/Vref pair. The window displays `.bmp` images found in `eye_diagrams/` under the grid. Black (RGB 0,0,0) is the fail/background color; pure green (RGB 0,255,0) represents pass in the two illustrative examples and in your own drawings. This is visual only, not a pass/fail calculation or measured electrical data.

macOS (Xcode command-line tools required), from the project folder:

    sh run_mac.sh

The first run downloads the official SDL3 3.4.22 macOS framework into ignored `.deps/`, verifies its SHA-256, then builds with clang. Nothing is installed system-wide. SDL is distributed under the zlib license included in `.deps/SDL3.framework/Resources/LICENSE.txt`.

Windows: install MSYS2, open its UCRT64 terminal, then from the project folder run:

    bash run_windows.bash

Do not run the Windows launcher in Git Bash or PowerShell. If the UCRT64 GCC and SDL3 packages are missing, the script asks before installing them with pacman. The Windows build has not been exercised on a Windows machine yet.

Use the on-screen Previous/Next buttons or Left/Right arrow keys to switch BMPs. Press R to rescan `eye_diagrams/` after adding files. Press Esc or close the window to quit. Resize the window to change cell size; the number of cells stays fixed. BMPs should have Vref 0 at the bottom (see `eye_diagrams/README.md`).

Snapshot test without a visible window:

    make test

To save a PNG manually for debugging:

    SDL_VIDEODRIVER=dummy ./bin/grid_window --snapshot grid_2026Dec30.png

# Eye diagram BMP files

Put your own `.bmp` images in this folder. The window lists them by filename, sorted alphabetically. Use Previous/Next or Left/Right to switch; press R to rescan after adding files. Restarting the program also rescans. PNG/JPEG are not read here.

The two included `synthetic_eye_*.bmp` files are illustrative pass-window graphics generated for testing, not measurements or electrical simulations. They contain only pure black (RGB 0,0,0) outside the pass region and pure green (RGB 0,255,0) inside it. The `zz_custom_eye_template_2026Dec30.bmp` is a 2560×1280 BMP whose entire pixel area is pure black, without guide lines; the application draws the grid over it. Copy the template to a new `.bmp` filename, paint your pass region pure green, and save it in this folder. Press R to rescan and select it. Do not overwrite the blank original.

The two examples and `Pattern1.bmp` have 128 columns by 64 rows, one pixel per delay/Vref cell. In the 2560×1280 drawing template, each cell is 20×20 pixels. The BMP bottom row maps to Vref 0 and its top row to Vref 63. The viewer stretches images to the grid, so prepare a high-resolution drawing to 128×64 for exact cell alignment.

For a hand-drawn closed green outline or an already-painted green region, run a single command with its BMP filename:

    python3 tools/prepare_eye.py eye_diagrams/new_outline_2026Dec30.bmp

The command fills a closed outline (if necessary), remaps each source tile by majority-green coverage, and overwrites the same file with a pure-black/pure-green 128×64 BMP. A grid-sized BMP is left unchanged on repeat runs. Invalid dimensions, ambiguous/open outlines and unsupported BMPs fail without replacing the file. This replacement discards full-resolution detail: keep a separate copy of the drawing if you need to edit it later. Press R or restart the viewer to load the result. `Pattern1.bmp` in this dated working copy was prepared from the filled supplied image.

For real input images, check their axis orientation before interpreting grid coordinates. A BMP with Vref 0 at its top will need vertical flipping before use. Only load BMPs from trusted sources; SDL's simple BMP loader is not hardened for untrusted files.

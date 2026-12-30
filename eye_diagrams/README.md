# Eye diagram BMP files

Put your own `.bmp` images in this folder. The window lists them by filename, sorted alphabetically. Use Previous/Next or Left/Right to switch; press R to rescan after adding files. Restarting the program also rescans. PNG/JPEG are not read here.

The two included `synthetic_eye_*.bmp` files are illustrative pass-window graphics generated for testing, not measurements or electrical simulations. They contain only pure black (RGB 0,0,0) outside the pass region and pure green (RGB 0,255,0) inside it. The `zz_custom_eye_template_2026Dec30.bmp` is a 2560×1280 BMP with gray 20-pixel cell guides, brighter major grid lines, delay numbers at the bottom and Vref numbers at the left. The guides are grayscale, not green, so they never become pass pixels when converted. Copy this template to a new `.bmp` filename, draw a closed contour in green, then run `tools/prepare_eye.py` below to fill and remap it; alternatively, paint an already-filled green region. Press R to rescan and select the finished BMP. Do not overwrite the original template. To generate a fresh copy with the same guides, use `python3 tools/create_eye_template.py eye_diagrams/new_template_2026Dec30.bmp` (the script refuses an existing output filename).

The two examples and `Pattern1.bmp` have 128 columns by 64 rows, one pixel per delay/Vref cell. In the 2560×1280 drawing template, each cell is 20×20 pixels. The BMP bottom row maps to Vref 0 and its top row to Vref 63. The viewer reduces any BMP whose dimensions are multiples of 128×64 to one green/black pixel per cell in memory. Click cells to change them and click Save to replace the selected BMP at 128×64 resolution. Make a copy of an upscale drawing before saving, because this discards the drawing's extra pixels.

For a hand-drawn closed green outline or an already-painted green region, run a single command with its BMP filename:

    python3 tools/prepare_eye.py eye_diagrams/new_outline_2026Dec30.bmp

The command fills a closed outline (if necessary), remaps each source tile by majority-green coverage, and overwrites the same file with a pure-black/pure-green 128×64 BMP. A grid-sized BMP is left unchanged on repeat runs. Invalid dimensions, ambiguous/open outlines and unsupported BMPs fail without replacing the file. This replacement discards full-resolution detail: keep a separate copy of the drawing if you need to edit it later. Press R or restart the viewer to load the result. `Pattern1.bmp` in this dated working copy was prepared from the filled supplied image.

For real input images, check their axis orientation before interpreting grid coordinates. A BMP with Vref 0 at its top will need vertical flipping before use. Only load BMPs from trusted sources; SDL's simple BMP loader is not hardened for untrusted files.

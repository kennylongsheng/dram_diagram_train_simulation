#!/usr/bin/env python3
"""Return the sorted index of a BMP name, or the count, for snapshot tests."""
import sys
from pathlib import Path

folder = Path(sys.argv[1])
files = sorted((p.name for p in folder.iterdir() if p.suffix.lower() == '.bmp'),
               key=lambda name: (name.lower(), name))
if sys.argv[2] == '--count':
    print(len(files))
else:
    print(files.index(sys.argv[2]))

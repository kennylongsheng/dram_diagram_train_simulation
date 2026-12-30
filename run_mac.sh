#!/bin/sh
set -eu
cd "$(dirname "$0")"
make
exec ./bin/grid_window "$@"

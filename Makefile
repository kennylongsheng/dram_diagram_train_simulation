CC = clang
CFLAGS = -std=c11 -Wall -Wextra -Werror

.PHONY: all test clean
all: bin/grid_window

.deps/.ready: scripts/bootstrap_sdl.sh
	sh scripts/bootstrap_sdl.sh
	@test -f .deps/SDL3.framework/SDL3
	@touch $@

bin/grid_window: src/grid_window.c .deps/.ready
	@mkdir -p bin
	$(CC) $(CFLAGS) -F.deps src/grid_window.c -framework SDL3 -Wl,-rpath,@executable_path/../.deps -o $@

test: bin/grid_window
	sh tests/test_grid_snapshot.sh ./bin/grid_window
	sh tests/test_delay_bottom.sh
	sh tests/test_eye_files.sh ./bin/grid_window
	sh tests/test_black_green.sh
	python3 -m unittest tests/test_template_axes.py -v
	python3 -m unittest tests/test_prepare_eye.py -v
	sh tests/test_pattern1.sh
	sh tests/test_editor.sh
	sh tests/test_launchers.sh

clean:
	rm -f bin/grid_window

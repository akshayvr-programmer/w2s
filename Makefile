.RECIPEPREFIX = >

CC      = gcc
CFLAGS  = -std=c11 -Wall -Wextra -Werror -O2 -fsanitize=address,undefined
PYTHON ?= python3

ENGINE_SRC = sw/engine/matmul.c
VECTORS    = build/matmul_vectors.bin

.PHONY: test test-golden test-c test-rtl clean

test: test-golden test-c test-rtl
> @echo ""
> @echo "ALL TESTS PASSED"

test-golden:
> $(PYTHON) model/golden.py

build:
> mkdir -p build

$(VECTORS): model/gen_vectors.py model/golden.py | build
> $(PYTHON) model/gen_vectors.py $@

build/test_matmul: $(ENGINE_SRC) sw/engine/test_matmul.c sw/engine/matmul.h | build
> $(CC) $(CFLAGS) $(ENGINE_SRC) sw/engine/test_matmul.c -o $@

build/test_requant: $(ENGINE_SRC) sw/engine/test_requant.c sw/engine/matmul.h | build
> $(CC) $(CFLAGS) $(ENGINE_SRC) sw/engine/test_requant.c -o $@

test-c: build/test_matmul build/test_requant $(VECTORS)
> ./build/test_matmul $(VECTORS)
> ./build/test_requant

test-rtl:
> $(MAKE) -C tb/mac
> @! grep -q "<failure" tb/mac/results.xml

clean:
> rm -rf build tb/*/sim_build tb/*/results.xml

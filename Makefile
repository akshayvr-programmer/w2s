.RECIPEPREFIX = >

CC      = gcc
CFLAGS  = -std=c11 -Wall -Wextra -Werror -O2 -fsanitize=address,undefined
PYTHON ?= python3

ENGINE_SRC  = sw/engine/matmul.c
VECTORS     = build/matmul_vectors.bin
LIN_VECTORS = build/linear_vectors.bin
RTL_TESTS   = mac pe systolic skew systolic_top
SIZED_TESTS = systolic skew systolic_top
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

# NEW: linear test vectors
$(LIN_VECTORS): model/gen_linear_vectors.py model/golden.py | build
> $(PYTHON) model/gen_linear_vectors.py $@

build/test_matmul: $(ENGINE_SRC) sw/engine/test_matmul.c sw/engine/matmul.h | build
> $(CC) $(CFLAGS) $(ENGINE_SRC) sw/engine/test_matmul.c -o $@

build/test_requant: $(ENGINE_SRC) sw/engine/test_requant.c sw/engine/matmul.h | build
> $(CC) $(CFLAGS) $(ENGINE_SRC) sw/engine/test_requant.c -o $@

# NEW: linear test program
build/test_linear: $(ENGINE_SRC) sw/engine/test_linear.c sw/engine/matmul.h | build
> $(CC) $(CFLAGS) $(ENGINE_SRC) sw/engine/test_linear.c -o $@

# CHANGED: now builds and runs the linear test too
test-c: build/test_matmul build/test_requant build/test_linear $(VECTORS) $(LIN_VECTORS)
> ./build/test_matmul $(VECTORS)
> ./build/test_requant
> ./build/test_linear $(LIN_VECTORS)

test-rtl:
> @for t in $(RTL_TESTS); do \
>   rm -rf tb/$$t/sim_build; \
>   $(MAKE) -C tb/$$t || exit 1; \
>   ! grep -q "<failure" tb/$$t/results.xml || { echo "RTL test $$t FAILED"; exit 1; }; \
> done
> @for t in $(SIZED_TESTS); do \
>   rm -rf tb/$$t/sim_build; \
>   $(MAKE) -C tb/$$t N=8 || exit 1; \
>   ! grep -q "<failure" tb/$$t/results.xml || { echo "RTL test $$t (N=8) FAILED"; exit 1; }; \
> done


clean:
> rm -rf build tb/*/sim_build tb/*/results.xml
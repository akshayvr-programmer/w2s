#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include "matmul.h"

static int read_exact(FILE *f, void *buf, size_t elem_size, size_t count)
{
    return fread(buf, elem_size, count, f) == count;
}

int main(int argc, char **argv)
{
    if (argc != 2) {
        fprintf(stderr, "usage: %s <vectors.bin>\n", argv[0]);
        return 2;
    }

    FILE *f = fopen(argv[1], "rb");
    if (f == NULL) {
        perror(argv[1]);
        return 2;
    }

    int32_t n_cases;
    if (!read_exact(f, &n_cases, sizeof n_cases, 1)) {
        fprintf(stderr, "could not read case count\n");
        return 2;
    }

    int failures = 0;
    for (int t = 0; t < n_cases; t++) {
        int32_t dims[3];
        if (!read_exact(f, dims, sizeof dims[0], 3)) {
            fprintf(stderr, "case %d: could not read dims\n", t);
            return 2;
        }
        int M = dims[0], K = dims[1], N = dims[2];

        int8_t  *A        = malloc((size_t)M * K * sizeof *A);
        int8_t  *B        = malloc((size_t)K * N * sizeof *B);
        int32_t *expected = malloc((size_t)M * N * sizeof *expected);
        int32_t *C        = malloc((size_t)M * N * sizeof *C);
        if (!A || !B || !expected || !C) {
            fprintf(stderr, "out of memory\n");
            return 2;
        }

        if (!read_exact(f, A, sizeof *A, (size_t)M * K) ||
            !read_exact(f, B, sizeof *B, (size_t)K * N) ||
            !read_exact(f, expected, sizeof *expected, (size_t)M * N)) {
            fprintf(stderr, "case %d: file ended early\n", t);
            return 2;
        }

        matmul_int8(A, B, C, M, K, N);

        for (int i = 0; i < M * N; i++) {
            if (C[i] != expected[i]) {
                printf("FAIL case %d (%dx%dx%d): index %d got %d expected %d\n",
                       t, M, K, N, i, C[i], expected[i]);
                failures++;
                break;
            }
        }

        free(A);
        free(B);
        free(expected);
        free(C);
    }

    fclose(f);
    printf("%d/%d cases passed\n", n_cases - failures, n_cases);
    return failures == 0 ? 0 : 1;
}

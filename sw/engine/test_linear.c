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
        fprintf(stderr, "usage: %s <linear_vectors.bin>\n", argv[0]);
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
    long saturated = 0, total = 0;
    for (int t = 0; t < n_cases; t++) {
        int32_t hdr[5];
        if (!read_exact(f, hdr, sizeof hdr[0], 5)) {
            fprintf(stderr, "case %d: could not read header\n", t);
            return 2;
        }
        int M = hdr[0], K = hdr[1], N = hdr[2];
        int32_t multiplier = hdr[3];
        int shift = hdr[4];

        int8_t  *x        = malloc((size_t)M * K);
        int8_t  *W        = malloc((size_t)K * N);
        int32_t *bias     = malloc((size_t)N * sizeof *bias);
        int8_t  *expected = malloc((size_t)M * N);
        int8_t  *y        = malloc((size_t)M * N);
        if (!x || !W || !bias || !expected || !y) {
            fprintf(stderr, "out of memory\n");
            return 2;
        }
        if (!read_exact(f, x, 1, (size_t)M * K) ||
            !read_exact(f, W, 1, (size_t)K * N) ||
            !read_exact(f, bias, sizeof *bias, (size_t)N) ||
            !read_exact(f, expected, 1, (size_t)M * N)) {
            fprintf(stderr, "case %d: file ended early\n", t);
            return 2;
        }

        linear_int8(x, W, bias, y, M, K, N, multiplier, shift);

        for (int i = 0; i < M * N; i++) {
            if (expected[i] == 127 || expected[i] == -128) saturated++;
            total++;
            if (y[i] != expected[i]) {
                printf("FAIL case %d (%dx%dx%d): index %d got %d expected %d\n",
                       t, M, K, N, i, y[i], expected[i]);
                failures++;
                break;
            }
        }
        free(x); free(W); free(bias); free(expected); free(y);
    }
    fclose(f);
    printf("%d/%d linear cases passed (%.1f%% of outputs saturated)\n",
           n_cases - failures, n_cases, 100.0 * saturated / total);
    return failures == 0 ? 0 : 1;
}

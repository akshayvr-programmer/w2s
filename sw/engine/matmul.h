#ifndef MATMUL_H
#define MATMUL_H

#include <stdint.h>

void matmul_int8(const int8_t *A, const int8_t *B, int32_t *C,
                 int M, int K, int N);

#endif

#ifndef MATMUL_H
#define MATMUL_H

#include <stdint.h>

void matmul_int8(const int8_t *A, const int8_t *B, int32_t *C,
                 int M, int K, int N);


int8_t requantize(int32_t acc, int32_t multiplier, int shift);
void linear_int8(const int8_t *x, const int8_t *W, const int32_t *bias,
                 int8_t *y, int M, int K, int N,
                 int32_t multiplier, int shift);
                 
#endif

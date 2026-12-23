#include "matmul.h"

void matmul_int8(const int8_t *A, const int8_t *B, int32_t *C,
                 int M, int K, int N)
{
    for (int i = 0; i < M; i++) {
        for (int j = 0; j < N; j++) {
            int32_t acc = 0;
            for (int k = 0; k < K; k++) {
                acc += (int32_t)A[i * K + k] * (int32_t)B[k * N + j];
            }
            C[i * N + j] = acc;
        }
    }
}

int8_t requantize(int32_t acc, int32_t multiplier, int shift){

    int64_t prod = (int64_t)acc*multiplier;

    if (shift > 0) {
        prod = (prod + (1LL<<(shift-1)))>>shift;

    }

    if (prod > 127) prod = 127;
    if (prod < -128) prod = -128;

    return (int8_t)prod;









}

void linear_int8(const int8_t *x, const int8_t *W, const int32_t *bias,
                 int8_t *y, int M, int K, int N,
                 int32_t multiplier, int shift) 
                 {
                    for (int i = 0; i < M; ++i) {
                        for (int j = 0; j < N; ++j) {
                            int32_t acc = bias[j];

                            for (int k = 0; k < K; ++k) {
                                acc += (int32_t)x[i*K + k]*(int32_t)W[k*N + j];

                            }

                            y[i*N + j] = requantize(acc, multiplier, shift);

                        }
                    }









                 }
                 
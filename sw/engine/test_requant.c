#include <stdio.h>
#include <stdint.h>
#include "matmul.h"

struct rq_case {
    int32_t acc;
    int32_t multiplier;
    int     shift;
    int8_t  expected;
};

static const struct rq_case cases[] = {
    {        1000,          1,  4,   63 },
    {       -1000,          1,  4,  -62 },
    {      100000,          1,  4,  127 },
    {           3,          1,  4,    0 },
    {     -100000,          1,  4, -128 },
    {          -8,          1,  4,    0 },
    {          -9,          1,  4,   -1 },
    {          50,          1,  0,   50 },
    {         300,          1,  0,  127 },
    {        -300,          1,  0, -128 },
    {        1000,          3,  5,   94 },
    {  2147483647, 1073741824, 31,  127 },
    { -2147483647 - 1, 1073741824, 31, -128 },
    {       12345, 1518500250, 40,   17 },
};

int main(void)
{
    int n = (int)(sizeof cases / sizeof cases[0]);
    int failures = 0;
    for (int t = 0; t < n; t++) {
        int8_t got = requantize(cases[t].acc, cases[t].multiplier, cases[t].shift);
        if (got != cases[t].expected) {
            printf("FAIL case %d: acc=%d mult=%d shift=%d got %d expected %d\n",
                   t, cases[t].acc, cases[t].multiplier, cases[t].shift,
                   got, cases[t].expected);
            failures++;
        }
    }
    printf("%d/%d requant cases passed\n", n - failures, n);
    return failures == 0 ? 0 : 1;
}
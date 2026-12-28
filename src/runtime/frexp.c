/* Watcom 10.5 MATH387R. Adapted from Deer-RE. */
#include "rtdouble.h"

double frexp(double x, int *exponent)
{
    Real r;
    int n = 0;

    r.value = x;
    if (r.value != 0.0) {
        n = (r.word[3] & REAL_EXPONENT) >> 4;
        /* Normalize the magnitude to [0.5, 1) by replacing the exponent
           with 1022. Preserve the original handling of subnormal inputs. */
        r.word[3] &= REAL_SIGN | REAL_FRACTION;
        r.word[3] |= 0x3fe0;
        n -= 0x3fe;
    }
    *exponent = n;
    return r.value;
}

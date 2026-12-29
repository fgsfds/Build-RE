/* Watcom math runtime adapted from Deer-RE 1a00edd.
 * See docs/C-RESTORATION-PROGRESS.md for the release profiles. */
#include "rtcvt.h"

extern void __Rnd2Int(double *, BigInt *);
#pragma aux __Rnd2Int "*" parm [eax] [edx] modify exact [eax edx];
extern int __CmpBigInt(int, BigInt *);
#pragma aux __CmpBigInt "*" parm [eax] [edx] value [eax] modify exact [eax edx];

#ifdef RELEASE_EU
#define in_eax(x) (x)
#define LAST_EXPONENT(x) ((int)(x))
#else
#define LAST_EXPONENT(x) (x)
extern int in_eax(int);
#pragma aux in_eax = parm [eax] value [eax] modify exact [];
#endif

int _Scale(int before, double x, int after, BigInt *number)
{
    if (before != after)
        x = _Scale10V(x, after - before);
    __Rnd2Int(&x, number);
    return __CmpBigInt(in_eax(after), number);
}

double _Scale10V(double x, int scale)
{
    typedef union { unsigned long bits[2]; double value; } Binary64;
    static const Binary64 positive_infinity = {{0, 0x7ff00000}};
    static const Binary64 negative_infinity = {{0, 0xfff00000}};
    static const Binary64 positive_maximum = {{0xffffffff, 0x7fefffff}};
    static const Binary64 negative_maximum = {{0xffffffff, 0xffefffff}};
    int n;
    double factor;
    const PowerOfTen *p;

    if (x == positive_infinity.value)
        x = positive_maximum.value;
    else if (x == negative_infinity.value)
        x = negative_maximum.value;

    /* Split the largest exponents before constructing the factor.
       The leading entry absorbs 216 powers of ten in a single step. */
    p = _BigPow10Table;
    if (scale < 0) {
        n = -scale;
        if (n > 308) {
            x /= _BigPow10Table[0].factor;
            n -= 216;
        }
    } else {
        n = scale;
        if (n > 308) {
            x *= _BigPow10Table[0].factor;
            n -= 216;
        }
    }

    factor = 1.0;
    for (;;) {
        if (n >= p->exponent) {
            factor *= p->factor;
            n -= p->exponent;
        }
        if (n == 0)
            break;
        if (LAST_EXPONENT(p->exponent) != 1)
            ++p;
    }
    if (scale < 0)
        x /= factor;
    else
        x *= factor;
    return x;
}

/* Watcom math runtime adapted from Deer-RE 1a00edd.
 * See docs/C-RESTORATION-PROGRESS.md for the release profiles. */
extern char *strcpy(char *, const char *);
#pragma intrinsic(strcpy);

#include "rtdouble.h"
#include "rtcvt.h"

/* Keep the low fraction words in EDX while EBX reads the high bits.
   This register constraint emits no instructions. */
extern unsigned fraction_edx(unsigned);
#pragma aux fraction_edx = parm nomemory [edx] value [edx] modify exact nomemory [];

#ifdef RELEASE_EU
#define MASK_BITS(x) ((int)(unsigned short)(x))
#else
#define MASK_BITS(x) (x)
extern unsigned short high_in_bx(unsigned short);
#pragma aux high_in_bx = parm [bx] value [bx] modify exact [];
#endif

int __Nan_Inf(double x, char *out)
{
    Real r;
    unsigned fraction;
#ifndef RELEASE_EU
    unsigned short high;
#endif
    char *p;

    r.value = x;
    if (MASK_BITS(r.word[3] & REAL_EXPONENT) == REAL_EXPONENT) {
        p = out;
        if (MASK_BITS(r.word[3] & REAL_SIGN))
            *p++ = '-';
#ifdef RELEASE_EU
        fraction = fraction_edx(r.word[2]) | (r.word[0] | r.word[1]);
        if ((fraction_edx(fraction) | (r.word[3] & REAL_FRACTION)) == 0)
#else
        fraction = r.word[2] | (r.word[0] | r.word[1]);
        fraction = fraction_edx(fraction);
        /* Mask BL before clearing BH. Only the four fraction bits
         * of the high word take part in the infinity test. */
        high = high_in_bx(r.word[3] & (0xff00 | REAL_FRACTION));
        if ((fraction | (high & 0xff)) == 0)
#endif
            strcpy(p, "inf");
        else
            strcpy(p, "nan");
        return 1;
    }
    return 0;
}

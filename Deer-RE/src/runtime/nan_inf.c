extern char *strcpy(char *, const char *);
#pragma intrinsic(strcpy);

#include "rtdouble.h"
#include "rtcvt.h"

/* Keep the low fraction words in EDX while EBX reads the high bits.
   This register constraint emits no instructions. */
extern unsigned fraction_edx(unsigned);
#pragma aux fraction_edx = parm nomemory [edx] value [edx] modify exact nomemory [];

int __Nan_Inf(double x, char *out)
{
    Real r;
    unsigned fraction;
    char *p;

    r.value = x;
    if ((int)(unsigned short)(r.word[3] & REAL_EXPONENT) == REAL_EXPONENT) {
        p = out;
        if ((int)(unsigned short)(r.word[3] & REAL_SIGN))
            *p++ = '-';
        fraction = fraction_edx(r.word[2]) | (r.word[0] | r.word[1]);
        if ((fraction_edx(fraction) | (r.word[3] & REAL_FRACTION)) == 0)
            strcpy(p, "inf");
        else
            strcpy(p, "nan");
        return 1;
    }
    return 0;
}

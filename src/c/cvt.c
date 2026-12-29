/* Watcom math runtime adapted from Deer-RE 1a00edd.
 * See docs/C-RESTORATION-PROGRESS.md for the release profiles. */
/* Keep the negation on the x87 stack. */
extern double through_fp(double);
#pragma aux through_fp = parm [8087] value [8087] modify exact [];
#include "rtcvt.h"

extern double frexp(double, int *);
extern double modf(double, double *);
extern void __Bin2String(BigInt *, char *, int);
#pragma aux __Bin2String "*";
extern char *strcpy(char *, const char *);
#pragma intrinsic(strcpy);

char *__cvt(double value, int digits, int *dec, int *sign, int format, char *out)
{
    unsigned char whole;
    char temp[20];
    double integer;
    BigInt number;
    int places, shift;

    *sign = 0;
    *dec = 0;
    if (__Nan_Inf(value, out))
        return out;
    number.word[0] = 0;
    number.word[1] = 0;
    number.word[2] = 0;
    number.word[3] = 0;
    if (value != 0.0) {
        if (value < 0.0) {
            *sign = -1;
            value = through_fp(-value);
        }
        /* Estimate decimal places by rounding 3/10 of the binary exponent. */
        frexp(value, dec);
        places = *dec;
        if (places < 0)
            places = -places;
        places = (places * 3 + 5) / 10;
        if (*dec < 0)
            places = -places;
        *dec = places;
        if (format == 'F')
            digits += places;
        if (digits >= 0) {
            if (digits > 16)
                digits = 16;
            whole = 0;
            if (modf(value, &integer) == 0.0 && digits > places) {
                ++whole;
                digits = places;
            }
            /* Carry into a new decimal place can change the number of
               digits needed for fixed-point output. */
            shift = _Scale(*dec, value, digits, &number);
            if (shift != 0) {
                *dec += shift;
                if (format == 'F' || whole)
                    digits += shift;
                if (digits < 1)
                    digits = 1;
                else if (digits > 16)
                    digits = 16;
                if (_Scale(*dec, value, digits, &number) > 0) {
                    ++*dec;
                    ++digits;
                }
            }
        }
        if (!(number.word[0] | number.word[1] | number.word[2] | number.word[3])) {
            *sign = 0;
            *dec = 0;
            if (format == 'F')
                digits -= places;
        }
    }
    if (digits < 1)
        digits = 1;
    else if (digits > 17)
        digits = 17;
    __Bin2String(&number, temp, digits);
    return strcpy(out, temp);
}

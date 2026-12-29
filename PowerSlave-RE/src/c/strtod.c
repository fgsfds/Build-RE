/* PowerSlave decimal parser adapted from Lot7P-RE 98dcca6 and Deer-RE 1a00edd.
 * See docs/C-RESTORATION-PROGRESS.md for the release profiles. */
#include "rtcvt.h"

#define NEGATIVE 1
#define EXP_NEGATIVE 2
#define DIGIT 4
#define POINT 8
#define MAX_DIGITS 17

extern void __ZBuf2F(char *, double *);
#pragma aux __ZBuf2F "*";

/* The decimal text pointer precedes the output address in the call. */
extern char *in_eax(char *);
#pragma aux in_eax = parm [eax] value [eax] modify exact [];
extern void __set_ERANGE(void);
extern const double _HugeValue;

double strtod(const char *text, char **endptr)
{
    const char *mark;
    const char *end;
    int places;
    double value;
    char digits[MAX_DIGITS + 1];
    int n, exponent;
    unsigned char flags, nonzero, ch;

    end = text;
    while ((ch = *text) == ' ' || (ch >= '\t' && ch <= '\r'))
        ++text;
    flags = 0;
    if (ch == '+')
        ++text;
    else if (ch == '-') {
        flags = NEGATIVE;
        ++text;
    }

    /* Count every significant digit and retain only the first 17. */
    n = 0;
    places = 0;
    nonzero = '0';
    for (;;) {
        ch = *text++;
        if (ch == '.') {
            if (flags & POINT)
                break;
            flags |= POINT;
        } else {
            if (ch < '0' || ch > '9')
                break;
            if (flags & POINT)
                ++places;
            nonzero |= ch;
            if (nonzero != '0') {
                if (n < MAX_DIGITS)
                    digits[n] = ch;
                ++n;
            }
            flags |= DIGIT;
        }
    }

    exponent = 0;
    if (flags & DIGIT) {
        if (ch == 'e' || ch == 'E' || ch == 'd' || ch == 'D') {
            /* An incomplete exponent leaves its marker unconsumed. */
            mark = text - 1;
            if ((ch = *text) == '+')
                ++text;
            else if (ch == '-') {
                flags |= EXP_NEGATIVE;
                ++text;
            }
            flags &= ~DIGIT;
            while ((ch = *text) >= '0' && ch <= '9') {
                if (exponent < 1000) {
                    exponent *= 10;
                    exponent += ch;
                    exponent -= '0';
                }
                flags |= DIGIT;
                ++text;
            }
            if (flags & EXP_NEGATIVE)
                exponent = -exponent;
            if (!(flags & DIGIT))
                text = mark;
        } else {
            --text;
        }
        end = text;
    }

    exponent -= places;
    if (n > MAX_DIGITS) {
        exponent += n - MAX_DIGITS;
        n = MAX_DIGITS;
    }
    while (n > 0 && digits[n - 1] == '0') {
        ++exponent;
        --n;
    }

    if (n == 0) {
        value = 0.0;
    } else {
        digits[n] = 0;
        __ZBuf2F(in_eax(digits), &value);
        /* This runtime bounds the adjusted exponent itself. */
        if (exponent > 308) {
            __set_ERANGE();
            if (flags & NEGATIVE)
                value = -_HugeValue;
            else
                value = _HugeValue;
        } else if (exponent < -325) {
            __set_ERANGE();
            value = 0.0;
        } else {
            if (exponent)
                value = _Scale10V(value, exponent);
            if (flags & NEGATIVE)
                value = -value;
        }
    }
    if (endptr)
        *endptr = (char *)end;
    return value;
}

/* Watcom 10.5 MATH387R. Adapted from Deer-RE. */
#include "rtcvt.h"

#define NEGATIVE 1
#define EXP_NEGATIVE 2
#define DIGIT 4
#define POINT 8
#define MAX_DIGITS 17

extern void __ZBuf2F(char *, double *);
#pragma aux __ZBuf2F "*";
extern void __set_ERANGE(void);
extern const double _HugeValue;

double strtod(const char *text, char **endptr)
{
    const char *mark;
    int places;
    const char *end;
    double value;
    char digits[MAX_DIGITS + 1];
    int n, exponent, magnitude;
    unsigned char flags, nonzero, ch;

    end = text;
    while ((int)(ch = *text) == ' ' || ((int)ch >= '\t' && (int)ch <= '\r'))
        ++text;
    flags = 0;
    if ((int)ch == '+')
        ++text;
    else if ((int)ch == '-') {
        flags = NEGATIVE;
        ++text;
    }

    /* The DOS input line and its decimal count fit in a signed long.
     * Count all significant digits, keeping the first 17 for __ZBuf2F. */
    n = 0;
    places = 0;
    nonzero = '0';
    for (;;) {
        ch = *text++;
        if ((int)ch == '.') {
            if ((int)(unsigned char)(flags & POINT))
                break;
            flags |= POINT;
        } else {
            if ((int)ch < '0' || (int)ch > '9')
                break;
            if ((int)(unsigned char)(flags & POINT))
                ++places;
            nonzero |= ch;
            if ((int)nonzero != '0') {
                if (n < MAX_DIGITS)
                    digits[n] = ch;
                ++n;
            }
            flags |= DIGIT;
        }
    }

    exponent = 0;
    if ((int)(unsigned char)(flags & DIGIT)) {
        if ((int)ch == 'e' || (int)ch == 'E') {
            /* An exponent without digits leaves the end pointer at e. */
            mark = text - 1;
            if ((int)(ch = *text) == '+')
                ++text;
            else if ((int)ch == '-') {
                flags |= EXP_NEGATIVE;
                ++text;
            }
            flags &= ~DIGIT;
            while ((int)(ch = *text) >= '0' && (int)ch <= '9') {
                if (exponent < 1000)
                    exponent = exponent * 10 + ch - '0';
                flags |= DIGIT;
                ++text;
            }
            if ((int)(unsigned char)(flags & EXP_NEGATIVE))
                exponent = -exponent;
            if (!((int)(unsigned char)(flags & DIGIT)))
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
    while (n > 0 && (int)digits[n - 1] == '0') {
        ++exponent;
        --n;
    }

    if (n == 0) {
        value = 0.0;
    } else {
        digits[n] = 0;
        __ZBuf2F(digits, &value);
        magnitude = exponent + n - 1;
        if (magnitude > 308) {
            __set_ERANGE();
            if ((int)(unsigned char)(flags & NEGATIVE))
                value = -_HugeValue;
            else
                value = _HugeValue;
        } else if (magnitude < -308) {
            __set_ERANGE();
            value = 0.0;
        } else {
            if (exponent)
                value = _Scale10V(value, exponent);
            if ((int)(unsigned char)(flags & NEGATIVE))
                value = -value;
        }
    }
    if (endptr)
        *endptr = (char *)end;
    return value;
}

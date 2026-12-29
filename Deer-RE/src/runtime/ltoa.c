/* Watcom register bindings adapted from Fate-RE. See README.md. */
#include "rtdigits.h"

extern unsigned remainder_in_edx(unsigned);
#pragma aux remainder_in_edx = parm [edx] value [edx] modify exact [];

char *ultoa(unsigned long value, char *out, int radix)
{
    char reversed[34];
    char *cursor = out;
    char *p = reversed + 1;
    unsigned digit;

    reversed[0] = 0;
    do {
        unsigned *slot;
        digit = (unsigned)radix;
        slot = divisor_slot(&digit, value);
        *slot = remainder_in_edx(value_in_eax() % *slot);
        value = value_in_eax();
        *p++ = Alphabet[digit];
    } while (value);
    do {
        *cursor++ = *--p;
    } while (*p);
    return out;
}

char *ltoa(long value, char *out, int radix)
{
    char *start = out;

    if (radix == 10 && value < 0) {
        value = (long)(0u - (unsigned long)value);
        *out++ = '-';
    }
    ultoa((unsigned long)value, out, radix);
    return start;
}

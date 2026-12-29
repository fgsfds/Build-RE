/* Watcom integer conversion adapted from Deer-RE 1a00edd and
 * Fate-RE 654f092. See docs/C-RESTORATION-PROGRESS.md. */
#include "rtdigits.h"

#ifndef RELEASE_EU
/* Keep EDI available to the caller throughout the conversion. Watcom
 * saves the return pointer on the stack and holds the radix in EBP.
 * The first cursor still comes directly from the incoming EDX. */
extern unsigned saved_edi(void);
#pragma aux saved_edi = value [edi] modify exact [];
extern void keep_edi(unsigned);
#pragma aux keep_edi = parm [edi] modify exact [];
extern char *output_in_edx(void);
#pragma aux output_in_edx = value [edx] modify exact [];
#endif
extern unsigned remainder_in_edx(unsigned);
#pragma aux remainder_in_edx = parm [edx] value [edx] modify exact [];

#ifdef RELEASE_EU
char *ultoa(unsigned long value, char *out, int radix)
#else
char *ultoa(unsigned long value, char *volatile out, int radix)
#endif
{
    char reversed[34];
#ifdef RELEASE_EU
    char *cursor = out;
#else
    unsigned saved = saved_edi();
    char *cursor = output_in_edx();
#endif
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
#ifndef RELEASE_EU
    keep_edi(saved);
#endif
    return out;
}

char *ltoa(long value, char *out, int radix);
char *_ltoa(long value, char *out, int radix)
{
    return ltoa(value, out, radix);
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

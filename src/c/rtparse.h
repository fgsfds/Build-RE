/* Watcom runtime adapted from Deer-RE 1a00edd.
 * See docs/C-RESTORATION-PROGRESS.md. */
#ifndef RUNTIME_PARSE_H
#define RUNTIME_PARSE_H

/* CLIB3R has separate int and long entries with the same 32-bit loop.
 * The bias reserves the first classification byte for EOF. */
extern const unsigned char _IsTable[];
extern unsigned in_ebx(unsigned);
#pragma aux in_ebx = parm nomemory [ebx] value [ebx] modify exact [];

enum { SPACE = 0x02, DIGIT = 0x20 };

/* PowerSlave tests a byte in memory. Exhumed widens the result of
 * the table lookup and the comparisons against the leading sign. */
#ifdef RELEASE_EU
#define SIGN_BYTE(ch) ((int)(ch))
#define CLASSIFIED(bit) (flags = _IsTable[(unsigned char)(*text + 1)] & (bit))
#else
#define SIGN_BYTE(ch) (ch)
#define CLASSIFIED(bit) (_IsTable[(unsigned char)(*text + 1)] & (bit))
#endif

DECIMAL_RESULT DECIMAL_ENTRY(const char *text)
{
    unsigned sum;
    unsigned char sign;
#ifdef RELEASE_EU
    unsigned flags;
#endif

    for (;;) {
        if (!CLASSIFIED(SPACE))
            break;
        ++text;
    }
    sign = *text;
    if (SIGN_BYTE(sign) == '+' || SIGN_BYTE(sign) == '-')
        ++text;
    sum = 0;
    for (;;) {
        if (!CLASSIFIED(DIGIT))
            break;
        sum = in_ebx(sum * 10);
        sum += *text++;
        sum -= '0';
    }
    if (SIGN_BYTE(sign) == '-')
        sum = -sum;
    return sum;
}

#endif

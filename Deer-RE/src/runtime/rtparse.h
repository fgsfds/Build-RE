#ifndef RDH_RTPARSE_H
#define RDH_RTPARSE_H

/* CLIB3R has separate int and long entries with the same 32-bit loop.
 * The bias reserves the first classification byte for EOF. */
extern const unsigned char _IsTable[];
extern unsigned in_ebx(unsigned);
#pragma aux in_ebx = parm nomemory [ebx] value [ebx] modify exact [];

enum { SPACE = 0x02, DIGIT = 0x20 };

DECIMAL_RESULT DECIMAL_ENTRY(const char *text)
{
    unsigned sum;
    unsigned char sign;
    unsigned flags;

    for (;;) {
        flags = _IsTable[(unsigned char)(*text + 1)] & SPACE;
        if (!flags)
            break;
        ++text;
    }
    sign = *text;
    if ((int)sign == '+' || (int)sign == '-')
        ++text;
    sum = 0;
    for (;;) {
        flags = _IsTable[(unsigned char)(*text + 1)] & DIGIT;
        if (!flags)
            break;
        sum = in_ebx(sum * 10);
        sum += *text++;
        sum -= '0';
    }
    if ((int)sign == '-')
        sum = -sum;
    return sum;
}

#endif

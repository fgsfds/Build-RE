#include "rtctype.h"

/* Decimal loop adapted from Deer-RE b37dde6. The table reserves slot
 * zero for EOF. Incrementing DL wraps 0xff to that slot. */
extern unsigned byte_register(unsigned char);
#pragma aux byte_register = parm [dl] value [edx] modify exact [];

int atoi(const char *);
#pragma aux atoi modify exact [eax];
int atoi(const char *text)
{
    unsigned sum;
    unsigned char sign;
    union { unsigned whole; unsigned char byte[4]; } digit;

    while (_IsTable[byte_register(*text + 1) & 0xff] & RT_SPACE)
        ++text;
    sign = *text;
    if (sign == '+' || sign == '-')
        ++text;

    sum = 0;
    while (_IsTable[byte_register(*text + 1) & 0xff] & RT_DIGIT) {
        sum *= 10;
        /* Watcom clears the full register before loading the digit. */
        digit.whole = 0;
        digit.byte[0] = *text;
        sum += digit.whole;
        ++text;
        sum -= '0';
    }
    if (sign == '-')
        sum = -sum;
    return sum;
}

static const char __based(__segname("_CODE")) Alphabet[] = "0123456789abcdefghijklmnopqrstuvwxyz";

/* Save the remainder in the radix slot and return the quotient. */
extern unsigned next_digit(unsigned, unsigned *);
#pragma aux next_digit = "xor edx,edx" "div dword ptr [ebx]" "mov [ebx],edx" \
    parm [eax] [ebx] value [eax] modify exact [eax edx];

char *ultoa(unsigned long value, char *out, int radix)
{
    char reversed[34];
    char *cursor = out;
    char *p = reversed + 1;
    unsigned digit;

    reversed[0] = 0;
    do {
        digit = radix;
        value = next_digit(value, &digit);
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

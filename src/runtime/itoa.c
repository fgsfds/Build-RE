static const char __based(__segname("_CODE")) Alphabet[] = "0123456789abcdefghijklmnopqrstuvwxyz";

/* Save the quotient in the radix slot and return the remainder. */
extern unsigned next_digit(unsigned, unsigned *);
#pragma aux next_digit = "xor edx,edx" "div dword ptr [ebx]" "mov [ebx],eax" \
    parm [eax] [ebx] value [edx] modify exact [eax edx];

char *utoa(unsigned int value, char *out, int radix)
{
    char reversed[34];
    char *cursor = out;
    char *p = reversed + 1;
    unsigned digit;

    reversed[0] = 0;
    do {
        digit = radix;
        *p++ = Alphabet[next_digit(value, &digit)];
        value = digit;
    } while (value);
    do {
        *cursor++ = *--p;
    } while (*p);
    return out;
}

char *itoa(int value, char *out, int radix)
{
    char *start = out;

    if (radix == 10 && value < 0) {
        value = (int)(0u - (unsigned int)value);
        *out++ = '-';
    }
    utoa((unsigned int)value, out, radix);
    return start;
}

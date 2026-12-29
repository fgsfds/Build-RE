/* The two scanners share __setbits and the CRT's CONST2 mask table. */
extern void __setbits(unsigned char *, const unsigned char *);
#pragma aux __setbits modify exact [eax edx];

/* The mask is widened in EAX before TEST. No instructions in this pragma. */
extern int mask_in_eax(int);
#pragma aux mask_in_eax = parm [eax] value [eax] modify exact [];
extern const unsigned char _Bits[8];

char *strpbrk(const char *text, const char *accept)
{
    unsigned char bits[32], ch;
    int entry;

    __setbits(bits, (const unsigned char *)accept);
    goto check;
    do {
        entry = bits[ch >> 3];
        if (entry & mask_in_eax(_Bits[ch & 7]))
            return (char *)text;
        ++text;
check:
        ch = (unsigned char)*text;
    } while (ch);
    return 0;
}

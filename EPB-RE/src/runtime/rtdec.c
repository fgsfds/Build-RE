/* Watcom DOS decimal readers. Bytes use the original ctype table,
 * including the wrap from input byte 255 to table index zero.
 * Both result types are 32-bit. Accumulate and negate as unsigned
 * values so overflow wraps before the native signed conversion. */
extern unsigned char decimal_ctype[];
#define SPACE(c) ((int)(unsigned char)(decimal_ctype[(unsigned char)((c) + 1)] & 2))
#define DIGIT(c) ((int)(unsigned char)(decimal_ctype[(unsigned char)((c) + 1)] & 32))

#ifdef DECIMAL_INT
int atoi(const char *s)
#else
long atol(const char *s)
#endif
{
    unsigned long v;
    unsigned char sign;
    unsigned prefix;
    while (SPACE(*s))
        s++;
    prefix = sign = *s;
    if (prefix == '+' || prefix == '-')
        s++;
    v = 0;
    while (DIGIT(*s)) {
        v = v * 10UL + *s - '0';
        s++;
    }
    if ((int)sign == '-')
        v = 0UL - v;
    return (long)v;
}

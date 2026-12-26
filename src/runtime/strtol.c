extern const unsigned char _IsTable[];
extern void __set_errno(int);
#pragma aux __set_errno modify exact [eax];
extern int tolower(int);
#pragma aux tolower modify exact [eax];

/* The high-water mark before multiplication, indexed by base - 2.
 * A wrapped addition is checked separately after including the digit. */
#define LIMIT(base) (0xffffffffUL / (base))
static unsigned long nearly_overflowing[] = {
    LIMIT(2), LIMIT(3), LIMIT(4), LIMIT(5), LIMIT(6), LIMIT(7), LIMIT(8),
    LIMIT(9), LIMIT(10), LIMIT(11), LIMIT(12), LIMIT(13), LIMIT(14), LIMIT(15),
    LIMIT(16), LIMIT(17), LIMIT(18), LIMIT(19), LIMIT(20), LIMIT(21), LIMIT(22),
    LIMIT(23), LIMIT(24), LIMIT(25), LIMIT(26), LIMIT(27), LIMIT(28), LIMIT(29),
    LIMIT(30), LIMIT(31), LIMIT(32), LIMIT(33), LIMIT(34), LIMIT(35), LIMIT(36)
};

static int radix_value(unsigned char c);

static unsigned long _stol(const char *text, char **end, int base, int is_signed)
{
    const char *volatile start;
    const char *p;
    unsigned char sign;
    unsigned char overflow;
    unsigned long value, old;
    int digit;
    unsigned flags;

    if (end)
        *end = (char *)text;
    p = text;
    for (;;) {
        flags = _IsTable[(unsigned char)(*p + 1)] & 2;
        if (!flags)
            break;
        ++p;
    }
    sign = *p;
    if ((int)sign == '+' || (int)sign == '-')
        ++p;
    if (base == 0) {
        if ((int)*p == '0' && ((int)p[1] == 'x' || (int)p[1] == 'X'))
            base = 16;
        else if ((int)*p == '0')
            base = 8;
        else
            base = 10;
    }
    if (base < 2 || base > 36) {
        __set_errno(13); /* EDOM */
        value = 0;
        goto done;
    }
    if (base == 16 && (int)*p == '0' && ((int)p[1] == 'x' || (int)p[1] == 'X'))
        p += 2;
    start = p;
    overflow = 0;
    value = 0;
    while ((digit = radix_value(*p)) < base) {
        if (value > nearly_overflowing[base - 2])
            overflow = 1;
        old = value;
        value = value * base + digit;
        if (value < old)
            overflow = 1;
        ++p;
    }
    if (p == start)
        p = text;
    if (end)
        *end = (char *)p;
    if (is_signed == 1 && value >= 0x80000000UL) {
        if (value != 0x80000000UL || (int)sign != '-')
            overflow = 1;
    }
    if (overflow) {
        __set_errno(14); /* ERANGE */
        if (!is_signed)
            return 0xffffffffUL;
        if ((int)sign == '-')
            return 0x80000000UL;
        return 0x7fffffffUL;
    }
    if ((int)sign == '-')
        value = -value;
done:
    return value;
}

unsigned long strtoul(const char *text, char **end, int base)
{
    return _stol(text, end, base, 0);
}

long strtol(const char *text, char **end, int base)
{
    return _stol(text, end, base, 1);
}

static int radix_value(unsigned char c)
{
    if ((int)c >= '0' && (int)c <= '9')
        return c - '0';
    c = tolower(c);
    /* Watcom splits the alphabet at each nine-letter boundary. */
    if ((int)c >= 'a' && (int)c <= 'i')
        return c - 'a' + 10;
    if ((int)c >= 'j' && (int)c <= 'r')
        return c - 'j' + 19;
    if ((int)c >= 's' && (int)c <= 'z')
        return c - 's' + 28;
    return 37;
}

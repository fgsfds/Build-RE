/* Watcom DOS runtime adapted from Deer-RE a705c95. See docs/C-RESTORATION-PROGRESS.md. */
#include "rtscan.h"

extern const unsigned char _IsTable[];
extern int tolower(int);
extern void *memset(void *, int, unsigned);

/* The table starts with EOF. Character indices wrap at eight bits. */
#ifdef RELEASE_EU
#define SCAN_BYTE(v) ((int)(v))
#define CLASS(c, bit) ((unsigned)(_IsTable[(unsigned char)((c) + 1)] & (bit)))
#else
#define SCAN_BYTE(v) (v)
#define CLASS(c, bit) (_IsTable[(unsigned char)((c) + 1)] & (bit))
#endif
#define SPACE(c) CLASS(c, 2)
#define DIGIT(c) CLASS(c, 32)
#define HAS(flag) (in->flags & (flag))

/* An explicit far pointer consumes two Watcom 386 stack slots. */
#define SLOT(type) ((sizeof(type) + 3) & ~3)
#define ARG(type) (*(type *)((*args += SLOT(type)) - SLOT(type)))
#define GET_PTR(type, dest) do { \
    if (HAS(FAR_PTR)) \
        dest = ARG(type __far *); \
    else if (HAS(NEAR_PTR)) \
        dest = ARG(type __near *); \
    else \
        dest = ARG(type *); \
} while (0)

static const unsigned char lst_mask[] = {1, 2, 4, 8, 16, 32, 64, 128};

#ifdef RELEASE_EU
static int cget(Input *in)
{
    return in->get(in);
}

static void uncget(int c, Input *in)
{
    in->unget(c, in);
}

#else
#define cget(in) ((in)->get(in))
#define uncget(c, in) ((in)->unget(c, in))
#endif

static const char *get_opt(const char *, Input *);
static int scan_white(Input *);
static int scan_char(Input *, char **);
static int scan_string(Input *, char **);
static void report_scan(Input *, char **, int);
static int scan_arb(Input *, char **, const char **);
static int scan_float(Input *, char **);
static int scan_int(Input *, char **, int, int);
static int radix_value(int);
static int cgetw(Input *);

int __scnf(Input *in, const char *format, char **args)
{
    int items, count;
    int ch, c, n;
    in->flags &= ~AT_END;
    items = 0;
    count = 0;
    while ((ch = *format++) != 0) {
        if (SPACE(ch)) {
            count += scan_white(in);
        } else if (ch != '%') {
            c = cget(in);
            if (c != ch) {
                if (!HAS(AT_END))
                    uncget(c, in);
                break;
            }
            ++count;
        } else {
            format = get_opt(format, in);
            ch = *format;
            if (ch)
                ++format;
            switch (ch) {
            case 'd':
                n = scan_int(in, args, 10, 1);
                goto match;
            case 'i':
                n = scan_int(in, args, 0, 1);
                goto match;
            case 'o':
                n = scan_int(in, args, 8, 1);
                goto match;
            case 'u':
                n = scan_int(in, args, 10, 0);
                goto match;
            case 'x':
            case 'X':
            case 'p':
                n = scan_int(in, args, 16, 1);
                goto match;
            case 'e':
            case 'E':
            case 'f':
            case 'g':
            case 'G':
                n = scan_float(in, args);
                goto match;
            case 's':
                n = scan_string(in, args);
                goto match;
            case '[':
                n = scan_arb(in, args, &format);
                goto match;
            case 'c':
                n = scan_char(in, args);
match:
                if (n <= 0)
                    goto done;
                count += n;
                if (HAS(STORE))
                    ++items;
                break;
            case 'n':
                report_scan(in, args, count);
                break;
            case '%':
                c = cget(in);
                if (c != ch) {
                    if (!HAS(AT_END))
                        uncget(c, in);
                    goto done;
                }
                ++count;
                break;
            }
        }
        if (HAS(AT_END)) {
            /* A trailing %n still reports the final input position. */
            if (SCAN_BYTE(*format) == '%') {
                ++format;
                format = get_opt(format, in);
                if (SCAN_BYTE(*format) == 'n')
                    report_scan(in, args, count);
            }
            break;
        }
    }
done:
    if (!items && HAS(AT_END))
        return -1;
    return items;
}

/* Preserve the accumulator across the digit classification. */
extern int scan_width(int);
#pragma aux scan_width = "" parm nomemory [edx] value [edx] modify exact nomemory [];

static const char *get_opt(const char *p, Input *in)
{
    int c, width;

    in->flags |= STORE;
    in->flags &= STORE | AT_END;
    in->width = -1;
    if (SCAN_BYTE(*p) == '*') {
        in->flags &= ~STORE;
        ++p;
    }
    c = *p;
    if (DIGIT(c)) {
        width = 0;
        do {
            width = scan_width(width) * 10 + (c - '0');
            c = *++p;
        } while (DIGIT(c));
        in->width = scan_width(width);
    }
    if (SCAN_BYTE(*p) == 'N') {
        in->flags |= NEAR_PTR;
        ++p;
    } else if (SCAN_BYTE(*p) == 'F') {
        in->flags |= FAR_PTR;
        ++p;
    }
    switch (*p) {
    case 'h':
        in->flags |= SHORT_ARG;
        ++p;
        break;
    case 'l':
    case 'w':
        in->flags |= LONG_ARG;
        ++p;
        break;
    case 'L':
        in->flags |= EXTENDED;
        ++p;
        break;
    }
    return p;
}

static int scan_white(Input *in)
{
    int c, n = 0;
    for (;;) {
        c = cget(in);
        if (!SPACE(c))
            break;
        ++n;
    }
    if (!HAS(AT_END))
        uncget(c, in);
    return n;
}

static int scan_char(Input *in, char **args)
{
    char __far *p;
    int c, width, n;
    if (HAS(STORE))
        GET_PTR(char, p);
    width = in->width;
    n = 0;
    if (width == -1)
        width = 1;
    while (width > 0) {
        c = cget(in);
        if (HAS(AT_END))
            break;
        ++n;
        --width;
        if (HAS(STORE)) {
            if (HAS(LONG_ARG)) {
                *(unsigned short __far *)p = c;
                p += 2;
            } else
                *p++ = c;
        }
    }
    return n;
}

static int scan_string(Input *in, char **args)
{
    char __far *p;
    int c, n;
    unsigned char size;
    if (HAS(LONG_ARG))
        size = sizeof(unsigned short);
    else if (HAS(SHORT_ARG))
        size = sizeof(char);
    else
        size = sizeof(*p);
    if (HAS(STORE))
        GET_PTR(char, p);
    n = 0;
    for (;;) {
        c = cget(in);
        if (!SPACE(c))
            break;
        ++n;
    }
    if (HAS(AT_END))
        n = 0;
    else {
        if (in->width--) {
            do {
                ++n;
                if (HAS(STORE)) {
                    if (SCAN_BYTE(size) == 1)
                        *p = c;
                    else
                        *(unsigned short __far *)p = c;
                    p += size;
                }
                c = cgetw(in);
                if (c == -1)
                    goto done;
            } while (!SPACE(c));
        }
        uncget(c, in);
    }
done:
    if (HAS(STORE) && n > 0) {
        if (SCAN_BYTE(size) == 1)
            *p = 0;
        else
            *(unsigned short __far *)p = 0;
    }
    return n;
}

static void report_scan(Input *in, char **args, int count)
{
    void __far *p;
    if (HAS(STORE)) {
        GET_PTR(void, p);
        if (HAS(SHORT_ARG))
            *(short __far *)p = count;
        else if (HAS(LONG_ARG))
            *(long __far *)p = count;
        else
            *(int __far *)p = count;
    }
}

static const char *makelist(const char *p, unsigned char *set)
{
    int c;
    memset(set, 0, 32);
    c = *p++;
    if (c) {
        do {
            set[c >> 3] |= lst_mask[c & 7];
            c = *p;
            if (!c)
                break;
            ++p;
        } while (c != ']');
    }
    return p;
}

static int scan_arb(Input *in, char **args, const char **format)
{
    unsigned char set[32];
    int invert, c, n;
    char __far *p;
    unsigned width;

    invert = SCAN_BYTE(**format) == '^';
    if (invert)
        ++*format;
    *format = makelist(*format, set);
    if (HAS(STORE))
        GET_PTR(char, p);
    width = in->width;
    n = 0;
    while (width > 0) {
        c = cget(in);
        if (HAS(AT_END))
            break;
        if ((((int)set[c >> 3] & (int)lst_mask[c & 7]) == 0) != invert) {
            uncget(c, in);
            break;
        }
        ++n;
        --width;
        if (HAS(STORE))
            *p++ = c;
    }
    if (HAS(STORE) && n > 0)
        *p = 0;
    return n;
}

extern void (*__EFG_scanf)(const char *, double *);

typedef union {
    unsigned raw;
    struct { unsigned short low, high; } word;
    unsigned char byte[4];
} FixedPoint;

static int scan_float(Input *in, char **args)
{
    double value;
    /* The original token buffer holds 79 characters and a NUL. */
    char buffer[80], *next, *p;
    int n, prefix, c, found;
    float __far *out;
    FixedPoint fraction, fixed;

    next = buffer;
    prefix = n = 0;
    for (;;) {
        c = cget(in);
        if (!SPACE(c))
            break;
        ++prefix;
    }
    if (HAS(AT_END))
        goto done;
    if (in->width-- == 0)
        goto unget;
    if (c == '+' || c == '-') {
        *next++ = c;
        ++prefix;
        if ((c = cgetw(in)) == -1)
            goto done;
    }
    if (!DIGIT(c) && c != '.')
        goto unget;
    fixed.raw = 0;
    found = 0;
    if (DIGIT(c)) {
        found = 1;
        do {
            *next++ = c;
            if (HAS(SHORT_ARG))
                fixed.word.high = fixed.word.high * 10 + c - '0';
            ++n;
            if ((c = cgetw(in)) == -1)
                goto done;
        } while (DIGIT(c));
    }

    if (c == '.') {
        *next++ = c;
        if ((c = cgetw(in)) == -1)
            goto done;
        if (!found && !DIGIT(c))
            goto unget;
        ++n;
        while (DIGIT(c)) {
            ++n;
            *next++ = c;
            if ((c = cgetw(in)) == -1)
                break;
        }
        if (HAS(SHORT_ARG)) {
            /* %hf builds a 16.16 value. Fold the fractional digits
             * from right to left with the next digit above bit 15. */
            fraction.raw = 0;
            p = next;
            while (SCAN_BYTE(*--p) != '.') {
                fraction.byte[2] = *p - '0';
                fraction.raw /= 10;
            }
            fixed.word.low = fraction.word.low;
        }
        if (c == -1)
            goto done;
    }

    if (!HAS(SHORT_ARG) && (c == 'e' || c == 'E')) {
        *next++ = c;
        ++n;
        if ((c = cgetw(in)) == -1)
            goto done;
        if (c == '+' || c == '-') {
            ++n;
            *next++ = c;
            if ((c = cgetw(in)) == -1)
                goto done;
        }
        if (!DIGIT(c)) {
            n = 0;
        } else {
            do {
                ++n;
                *next++ = c;
                if ((c = cgetw(in)) == -1)
                    goto done;
            } while (DIGIT(c));
        }
    }
unget:
    uncget(c, in);
done:
    if (n > 0) {
        n += prefix;
        if (HAS(STORE)) {
            *next = 0;
            if (HAS(SHORT_ARG)) {
                if (SCAN_BYTE(buffer[0]) == '-')
                    fixed.raw = -fixed.raw;
            } else
                __EFG_scanf(buffer, &value);
            GET_PTR(float, out);
            if (HAS(SHORT_ARG))
                *(unsigned __far *)out = fixed.raw;
            else if (HAS(LONG_ARG) || HAS(EXTENDED))
                *(double __far *)out = value;
            else
                *out = (float)value;
        }
    }
    return n;
}

static int scan_int(Input *in, char **args, int base, int allow_sign)
{
    unsigned long value = 0;
    int prefix, n, c, digit;
    unsigned sign;
    void __far *p;

    prefix = n = 0;
    for (;;) {
        c = cget(in);
        if (!SPACE(c))
            break;
        ++prefix;
    }
    if (HAS(AT_END))
        goto done;
    if (in->width-- == 0)
        goto unget;

    sign = '+';
    if (allow_sign && (c == '+' || c == '-')) {
        ++prefix;
        sign = c;
        if ((c = cgetw(in)) == -1)
            goto done;
    }

    if (base == 0) {
        if (c == '0') {
            n = 1;
            if ((c = cgetw(in)) == -1)
                goto done;
            if (c == 'x' || c == 'X') {
                n = 0;
                prefix += 2;
                if ((c = cgetw(in)) == -1)
                    goto done;
                base = 16;
            } else
                base = 8;
        } else
            base = 10;
    } else if (base == 16 && c == '0') {
        n = 1;
        if ((c = cgetw(in)) == -1)
            goto done;
        if (c == 'x' || c == 'X') {
            n = 0;
            prefix += 2;
            if ((c = cgetw(in)) == -1)
                goto done;
        }
    }
    for (;;) {
        digit = radix_value(c);
        if (digit >= base)
            break;
        value = value * base + digit;
        ++n;
        if ((c = cgetw(in)) == -1)
            goto done;
    }
    /* The segment separator needs bit 7, which get_opt clears even for %p. */
    if (c == ':' && HAS(POINTER)) {
        for (;;) {
            ++n;
            if ((c = cgetw(in)) == -1)
                goto done;
            digit = radix_value(c);
            if (digit >= base)
                break;
            value = value * base + digit;
        }
    }
unget:
    uncget(c, in);
done:
    /* Early EOF and zero width skip the sign read. */
    if (n > 0) {
        if (sign == '-')
            value = -value;
        n += prefix;
        if (HAS(STORE)) {
            GET_PTR(void, p);
            if (HAS(SHORT_ARG))
                *(short __far *)p = value;
            else if (HAS(LONG_ARG))
                *(long __far *)p = value;
            else
                *(int __far *)p = value;
        }
    }
    return n;
}

static int radix_value(int c)
{
    if (c >= '0' && c <= '9')
        return c - '0';
    c = tolower(c);
    if (c >= 'a' && c <= 'f')
        return c - 'a' + 10;
    return 16;
}

static int cgetw(Input *in)
{
    if (in->width--) {
        int c = cget(in);
        if (!HAS(AT_END))
            return c;
    }
    return -1;
}

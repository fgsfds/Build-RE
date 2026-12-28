/* Watcom 10.5 CLIB3R scanner adapted from Deer-RE. Callers supply
 * ordinary 32-bit argument slots or two slots for a far pointer. */
#include "scanctx.h"

enum { STORE = 1, AT_END = 2, FAR_PTR = 4, NEAR_PTR = 8, SHORT_ARG = 16,
       LONG_ARG = 32, EXTENDED = 64, POINTER = 128 };

extern const unsigned char _IsTable[];
extern int tolower(int);
extern void *memset(void *, int, unsigned);

/* The table starts with EOF. Character indices wrap at eight bits. */
#define CLASS(c, bit) ((unsigned)(_IsTable[(unsigned char)((c) + 1)] & (bit)))
#define SPACE(c) CLASS(c, 2)
#define DIGIT(c) CLASS(c, 32)
#define HAS(flag) (in->flags[0] & (flag))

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

static int cget(ScanContext *in)
{
    return in->read(in);
}

static void uncget(int c, ScanContext *in)
{
    in->unread(c, in);
}

static const char *get_opt(const char *, ScanContext *);
static int scan_white(ScanContext *);
static int scan_char(ScanContext *, char **);
static int scan_string(ScanContext *, char **);
static void report_scan(ScanContext *, char **, int);
static int scan_arb(ScanContext *, char **, const char **);
static int scan_float(ScanContext *, char **);
static int scan_int(ScanContext *, char **, int, int);
static int radix_value(int);
static int cgetw(ScanContext *);

int __scnf(ScanContext *in, const char *format, char **args)
{
    int items, count;
    int ch, c, n;
    in->flags[0] &= ~AT_END;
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
            if ((int)*format == '%') {
                ++format;
                format = get_opt(format, in);
                if ((int)*format == 'n')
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
#pragma aux scan_width = parm nomemory [edx] value [edx] modify exact nomemory [];

static const char *get_opt(const char *p, ScanContext *in)
{
    int c, width;

    in->flags[0] |= STORE;
    in->flags[0] &= STORE | AT_END;
    in->width = -1;
    if ((int)*p == '*') {
        in->flags[0] &= ~STORE;
        ++p;
    }
    c = *p;
    if (DIGIT(c)) {
        width = 0;
        do {
            width = (int)((unsigned)scan_width(width) * 10 + (c - '0'));
            c = *++p;
        } while (DIGIT(c));
        in->width = scan_width(width);
    }
    if ((int)*p == 'N') {
        in->flags[0] |= NEAR_PTR;
        ++p;
    } else if ((int)*p == 'F') {
        in->flags[0] |= FAR_PTR;
        ++p;
    }
    switch (*p) {
    case 'h':
        in->flags[0] |= SHORT_ARG;
        ++p;
        break;
    case 'l':
    case 'w':
        in->flags[0] |= LONG_ARG;
        ++p;
        break;
    case 'L':
        in->flags[0] |= EXTENDED;
        ++p;
        break;
    }
    return p;
}

static int scan_white(ScanContext *in)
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

static int scan_char(ScanContext *in, char **args)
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

static int scan_string(ScanContext *in, char **args)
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
                    if ((int)size == 1)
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
        if ((int)size == 1)
            *p = 0;
        else
            *(unsigned short __far *)p = 0;
    }
    return n;
}

static void report_scan(ScanContext *in, char **args, int count)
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

static int scan_arb(ScanContext *in, char **args, const char **format)
{
    unsigned char set[32];
    int invert, c, n;
    char __far *p;
    unsigned width;

    invert = (int)**format == '^';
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

static int scan_float(ScanContext *in, char **args)
{
    double value;
    /* The DOS format and input must limit the token to 79 bytes plus NUL. */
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
            while ((int)*--p != '.') {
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
                if ((int)buffer[0] == '-')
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

static int scan_int(ScanContext *in, char **args, int base, int allow_sign)
{
    unsigned long value = 0;
    int prefix, n, c, digit;
    /* The Watcom 386 epilogue tests this addressable unsigned word even on
     * early
     * EOF or a zero field width. In both cases value and n are zero,
     * so either outcome leaves the result unchanged and stores nothing.
     * The target has no trap representation for an unsigned word. */
    unsigned sign[1];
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

    sign[0] = '+';
    if (allow_sign && (c == '+' || c == '-')) {
        ++prefix;
        sign[0] = c;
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
    if (sign[0] == '-')
        value = -value;
    if (n > 0) {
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

static int cgetw(ScanContext *in)
{
    if (in->width--) {
        int c = cget(in);
        if (!HAS(AT_END))
            return c;
    }
    return -1;
}

/* Watcom DOS runtime adapted from Deer-RE 0562f2d. See docs/C-RESTORATION-PROGRESS.md. */
/* The CLIB3R driver and its nine private helpers share one unit. */
#include "rtput.h"

enum {
    ALT = 1, BLANK = 2, PLUS = 4, LEFT = 8,
    SHORT_ARG = 0x10, LONG_ARG = 0x20, NEAR_ARG = 0x40, FAR_ARG = 0x80
};

extern char *itoa(int, char *, int);
extern int toupper(int);
extern unsigned strlen(const char *);
#pragma intrinsic(strlen)

static const char *evalflags(const char *, FormatState *);

/* These contracts constrain register allocation without emitting code. */
extern unsigned char plus_flags(unsigned char);
extern unsigned char sign_flags(unsigned char);
#ifdef RELEASE_EU
#pragma aux plus_flags = "" parm nomemory [cl] value [cl] modify exact nomemory [];
#pragma aux sign_flags = "" parm nomemory [ch] value [ch] modify exact nomemory [];
#else
#pragma aux plus_flags = "" parm nomemory [ch] value [ch] modify exact nomemory [];
#pragma aux sign_flags = "" parm nomemory [bl] value [bl] modify exact nomemory [];
#endif
extern int wide_limit(int);
#pragma aux wide_limit = "" parm nomemory [esi] value [esi] modify exact nomemory [];

extern char *ltoa(long, char *, int);
extern char *ultoa(unsigned long, char *, int);
static void zupstr(unsigned char *);

/* Watcom advances the argument cursor in four-byte slots. A far pointer
 * has a 32-bit offset and 16-bit selector and consumes two slots. */
#define SLOT(type) ((sizeof(type) + 3) & ~3)
#define ARG(type) (*(type *)((*args += SLOT(type)) - SLOT(type)))
#define HAS(flag) (FORMAT_BYTE((unsigned char)(f.flags & (flag))))
#define WRITE_COUNT(type) do { \
    if (HAS(FAR_ARG)) \
        *ARG(type __far *) = f.count; \
    else if (HAS(NEAR_ARG)) \
        *ARG(type __near *) = f.count; \
    else \
        *ARG(type *) = f.count; \
} while (0)

/* PowerSlave prepares the three addresses in argument order and
 * loads the state before an immediate padding character. These
 * identities describe register use and emit no instructions. */
#ifdef RELEASE_EU
#define padding_state(p) (p)
#else
extern char *conversion_buffer(char *);
#pragma aux conversion_buffer = "" parm nomemory [eax] value [eax] modify exact nomemory [];
extern FormatState *conversion_state(FormatState *);
#pragma aux conversion_state = "" parm nomemory [ebx] value [ebx] modify exact nomemory [];
extern const char *empty_string(const char *);
#pragma aux empty_string = "" parm nomemory [ecx] value [ecx] modify exact nomemory [];
extern FormatState *padding_state(FormatState *);
#pragma aux padding_state = "" parm nomemory [eax] value [eax] modify exact nomemory [];
#endif

static const char *getprintspecs(const char *, char **, FormatState *);
static char __far *formstring(char *, char **, FormatState *, const char *);

int __prtf(void *destination, const char *format, char **args, PutCharacter writer)
{
    const char *pattern;
    FormatState f;
    char buffer[40];
    const char *prefix;
    char __far *text;
    char empty;

    empty = 0;
    f.destination = destination;
    f.flags = 0;
    f.count = 0;
    pattern = format;
    while (*pattern) {
        if (FORMAT_BYTE(*pattern) != '%') {
            writer(&f, *pattern++);
            continue;
        }
        pattern = getprintspecs(pattern + 1, args, &f);
        f.conversion = *pattern++;
        if (!f.conversion)
            break;
        if (FORMAT_BYTE(f.conversion) == 'n') {
            if (HAS(LONG_ARG))
                WRITE_COUNT(long);
            else if (HAS(SHORT_ARG))
                WRITE_COUNT(short);
            else
                WRITE_COUNT(int);
            continue;
        }

#ifdef RELEASE_EU
        text = formstring(buffer, args, &f, &empty);
#else
        {
            char *digits = conversion_buffer(buffer);
            FormatState *state = conversion_state(&f);
            const char *zero = empty_string(&empty);
            text = formstring(digits, args, state, zero);
        }
#endif
        if (!HAS(LEFT) && FORMAT_BYTE(f.pad) == ' ')
            while (--f.width >= 0)
                writer(&f, f.pad);
        prefix = f.prefix;
        while (*prefix)
            writer(&f, *prefix++);
        while (f.precision_zeros--)
            writer(padding_state(&f), '0');
        if (!HAS(LEFT) && FORMAT_BYTE(f.pad) != ' ')
            while (--f.width >= 0)
                writer(&f, f.pad);
        if (FORMAT_BYTE(f.conversion) == 's' || FORMAT_BYTE(f.conversion) == 'S') {
            if (HAS(LONG_ARG)) {
                while (f.length--) {
                    writer(&f, *text);
                    text += 2;
                }
            } else {
                while (f.length--) {
                    writer(&f, *text);
                    ++text;
                }
            }
        } else {
            while (f.length--) {
                writer(&f, *text);
                ++text;
            }
        }
        if (HAS(LEFT) && f.width > 0)
            while (f.width--)
                writer(padding_state(&f), ' ');
    }
    return f.count;
}

static const char *getprintspecs(const char *p, char **args, FormatState *f)
{
    f->prefix[0] = 0;
    f->pad = ' ';
    p = evalflags(p, f);
    f->width = 0;
    if (FORMAT_BYTE(*p) >= '0' && FORMAT_BYTE(*p) <= '9') {
        do {
            f->width = 10 * f->width + (*p - '0');
            ++p;
        } while (FORMAT_BYTE(*p) >= '0' && FORMAT_BYTE(*p) <= '9');
    } else if (FORMAT_BYTE(*p) == '*') {
        f->width = ARG(int);
        if (f->width < 0) {
            f->width = -f->width;
            f->flags |= LEFT;
        }
        ++p;
    }
    f->length = -1;
    if (FORMAT_BYTE(*p) == '.') {
        ++p;
        f->length = 0;
        if (FORMAT_BYTE(*p) == '*') {
            f->length = ARG(int);
            if (f->length < 0)
                f->length = -1;
            ++p;
        } else {
            while (FORMAT_BYTE(*p) >= '0' && FORMAT_BYTE(*p) <= '9') {
                f->length = 10 * f->length + (*p - '0');
                ++p;
            }
        }
    }
    switch (*p) {
    case 'l':
    case 'w':
        f->flags |= LONG_ARG;
        ++p;
        break;
    case 'h':
        f->flags |= SHORT_ARG;
        ++p;
        break;
    case 'L':
        f->flags |= NEAR_ARG;
        ++p;
        break;
    case 'F':
        f->flags |= FAR_ARG;
        ++p;
        break;
    case 'N':
        f->flags |= NEAR_ARG;
        ++p;
        break;
    }
    return p;
}

static const char *evalflags(const char *p, FormatState *f)
{
    f->flags = 0;
    for (;;) {
        if (FORMAT_BYTE(*p) == '-')
            f->flags |= LEFT;
        else if (FORMAT_BYTE(*p) == '#')
            f->flags |= ALT;
        else if (FORMAT_BYTE(*p) == '+') {
#ifdef RELEASE_EU
            f->flags = sign_flags(plus_flags(f->flags | PLUS)) & ~BLANK;
#else
            f->flags = plus_flags(f->flags | PLUS);
            f->flags = sign_flags(f->flags) & ~BLANK;
#endif
        } else if (FORMAT_BYTE(*p) == ' ') {
            if (!(FORMAT_BYTE((unsigned char)(f->flags & PLUS))))
                f->flags |= BLANK;
        } else if (FORMAT_BYTE(*p) == '0')
            f->pad = '0';
        else
            break;
        ++p;
    }
    return p;
}

static int far_strlen(const char __far *s, int limit)
{
    int n = 0;
    while (*s++ && n != limit)
        ++n;
    return n;
}

static int far_other_strlen(const void __far *text, int limit)
{
    int n = 0;
    const unsigned short __far *p = (const unsigned short __far *)text;
    limit = wide_limit(limit);
    while (*p++ && n != limit)
        ++n;
    return n;
}

static void fmt4hex(unsigned number, char *out, int width)
{
    int n, len;

    itoa(number, out, 16);
    len = strlen(out);
    /* Pointer components have four selector or eight offset digits. */
    for (n = width - 1; len; --n)
        out[n] = out[--len];
    while (n >= 0) {
        out[n] = '0';
        --n;
    }
    out[width] = 0;
}

/* The short modifier on %f selects signed 16.16 fixed point. */
static void FixedPoint_Format(char *p, long value, FormatState *f)
{
    union {
        unsigned long bits;
        unsigned short word[2];
        unsigned char byte[4];
    } amount;
    char *first;
    int n;

    amount.bits = value;
    if (value < 0) {
        *p++ = '-';
        amount.bits = 0UL - value;
    }
    if (f->length == -1)
        f->length = 4;
    itoa(amount.word[1], p, 10);
    first = p;
    while (*p)
        ++p;
    if (f->length) {
        *p++ = '.';
        for (n = 0; n < f->length; ++n) {
            amount.word[1] = 0;
            amount.bits *= 10;
            *p++ = '0' + amount.byte[2];
        }
        *p = 0;
    }
    /* Round the last digit and propagate any carry past the point. */
#ifdef RELEASE_EU
    if ((unsigned)(amount.word[0] & 0x8000)) {
#else
    if (amount.byte[1] & 0x80) {
#endif
        for (;;) {
            if (p == first) {
                *p++ = '1';
                while (FORMAT_BYTE(*p) == '0')
                    ++p;
                if (FORMAT_BYTE(*p) == '.') {
                    *p++ = '0';
                    *p++ = '.';
                    while (FORMAT_BYTE(*p) == '0')
                        ++p;
                }
                *p++ = '0';
                *p = 0;
                break;
            }
            --p;
            if (FORMAT_BYTE(*p) == '.')
                --p;
            if (FORMAT_BYTE(*p) != '9') {
                ++*p;
                break;
            }
            *p = '0';
        }
    }
}

/* The original callback returns a segmented text pointer in DX:EAX. */
typedef char __far *FloatFormatter(char *, char **, FormatState *);
#pragma aux FloatFormatter parm [eax] [edx] [ebx] value [dx eax] modify exact [eax edx ebx ecx];
extern FloatFormatter *__EFG_printf;

static char __far *float_format(char *, char **, FormatState *);
#pragma aux float_format parm [eax] [edx] [ebx] value [dx eax] modify exact [eax edx ebx ecx];
static char __far *float_format(char *buffer, char **arguments, FormatState *state)
{
    return __EFG_printf(buffer, arguments, state);
}

#define MEASURE_DIGITS() do { \
    if (f->length == 0 && FORMAT_BYTE(*buffer) == '0') \
        *text = 0; \
    length = far_strlen(text, -1); \
} while (0)
#define FLAG(bit) (FORMAT_BYTE((unsigned char)(f->flags & (bit))))
#define NO_SIGN() (f->flags &= ~(BLANK | PLUS))

static char __far *formstring(char *buffer, char **args, FormatState *f, const char *empty)
{
    char __far *text;
    char __near *near_string;
    int numeric, radix, length;
    unsigned long value;

    numeric = 1;
    text = buffer;
    f->precision_zeros = 0;
    switch (f->conversion) {
    case 'u':
    case 'o':
    case 'x':
    case 'X':
        if (FLAG(LONG_ARG))
            value = ARG(unsigned long);
        else if (FLAG(SHORT_ARG))
            value = (unsigned short)ARG(unsigned);
        else
            value = ARG(unsigned);
        NO_SIGN();
        /* fall through */
    case 'd':
    case 'i':
        if (f->length != -1)
            f->pad = ' ';
        break;
    }

    radix = 10;
    switch (f->conversion) {
    case 'f':
    case 'F':
        if (FLAG(SHORT_ARG)) {
            FixedPoint_Format(buffer, ARG(long), f);
            text = buffer;
            length = far_strlen(text, -1);
            break;
        }
        /* fall through */
    case 'e':
    case 'E':
    case 'g':
    case 'G':
        text = float_format(buffer, args, f);
        length = far_strlen(text, -1);
        break;
    case 'o':
        radix = 8;
        if (FLAG(ALT))
            *buffer++ = '0';
        ltoa(value, buffer, radix);
        MEASURE_DIGITS();
        break;
    case 'i':
    case 'd':
        /* Both signed modifiers share ltoa. The plain int uses itoa. */
        if (FLAG(LONG_ARG))
            ltoa(ARG(long), buffer, radix);
        else if (FLAG(SHORT_ARG))
            ltoa((short)ARG(int), buffer, radix);
        else
            itoa(ARG(int), buffer, radix);
        MEASURE_DIGITS();
        break;
    case 's':
    case 'S':
        /* A null pointer selects the empty byte in the caller frame.
         * Preserve the distinct near, far and default argument paths. */
        if (FLAG(FAR_ARG)) {
            char __far *far_string = ARG(char __far *);
            if (far_string != 0)
                text = far_string;
            else
                text = (char *)empty;
        } else if (FLAG(NEAR_ARG)) {
            near_string = ARG(char __near *);
            if (near_string != 0)
                text = near_string;
            else
                text = (char *)empty;
        } else {
            char *string = ARG(char *);
            if (string != 0)
                text = string;
            else
                text = (char *)empty;
        }
        NO_SIGN();
        numeric = 0;
        /* %S takes a counted string. Its leading count uses the same
         * element width as the characters. */
        if (FORMAT_BYTE(f->conversion) == 'S') {
            if (FLAG(LONG_ARG)) {
                length = *(unsigned short __far *)text;
                text += 2;
            } else {
                length = *text++;
            }
        } else if (FLAG(LONG_ARG)) {
            length = far_other_strlen(text, f->length);
        } else {
            length = far_strlen(text, f->length);
        }
        break;
    case 'X':
    case 'x':
        if (FLAG(ALT) && value) {
            f->prefix[0] = '0';
            f->prefix[1] = f->conversion;
            f->prefix[2] = 0;
        }
        radix = 16;
        /* fall through */
    case 'u':
        ultoa(value, buffer, radix);
        if (FORMAT_BYTE(f->conversion) == 'X')
            zupstr((unsigned char *)buffer);
        MEASURE_DIGITS();
        break;
    case 'p':
    case 'P':
        if (f->width == 0) {
            if (FLAG(FAR_ARG))
                f->width = 13;
            else
                f->width = 8;
        }
        NO_SIGN();
        value = ARG(unsigned);
        if (FLAG(FAR_ARG)) {
            fmt4hex(ARG(unsigned) & 0xffff, buffer, 4);
            buffer[4] = ':';
            fmt4hex(value, buffer + 5, 8);
        } else {
            fmt4hex(value, buffer, 8);
        }
        if (FORMAT_BYTE(f->conversion) == 'P')
            zupstr((unsigned char *)buffer);
        length = far_strlen(text, -1);
        break;
    case 'c':
        buffer[0] = ARG(int);
        buffer[1] = 0;
        f->length = 1;
        NO_SIGN();
        numeric = 0;
        length = 1;
        break;
    default:
        f->width = 0;
        buffer[0] = f->conversion;
        buffer[1] = 0;
        f->length = 1;
        NO_SIGN();
        numeric = 0;
        length = 1;
        break;
    }

    if (numeric) {
        if (FORMAT_BYTE(*text) == '-') {
            ++text;
            --length;
            f->prefix[0] = '-';
            f->prefix[1] = 0;
        } else if (FLAG(BLANK)) {
            f->prefix[0] = ' ';
            f->prefix[1] = 0;
        } else if (FLAG(PLUS)) {
            f->prefix[0] = '+';
            f->prefix[1] = 0;
        }
        if (length > f->length)
            f->length = length;
        else
            f->precision_zeros = f->length - length;
    }
    if (FORMAT_BYTE(f->pad) == '*') {
        f->prefix[0] = 0;
        NO_SIGN();
    }
    if ((f->length == -1 || length < f->length) && FORMAT_BYTE(f->conversion) != 'c')
        f->length = length;
    f->width -= far_strlen(f->prefix, -1) + f->length + f->precision_zeros;
    return text;
}

static void zupstr(unsigned char *s)
{
    while (*s) {
        *s = toupper(*s);
        ++s;
    }
}

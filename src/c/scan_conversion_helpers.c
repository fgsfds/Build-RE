#include "scanctx.h"

/* Watcom 9.01 formatted input, adapted from Deer-RE's scnf.c. These
   conversions share the argument cursor and preserve ES for the caller.
   Width and counter behavior follow Lot7P, including stores on failure. */
typedef struct lot7p_scan_state Input;
enum { STORE = 1, AT_END = 2, FAR_PTR = 4, NEAR_PTR = 8, SHORT_ARG = 16,
       LONG_ARG = 32, EXTENDED = 64, POINTER = 128 };

extern const unsigned char lot7p_character_class[257];
extern const unsigned char lot7p_scan_masks[8];
extern int lot7p_scan_read_limited(Input *);
extern int lot7p_scan_decode_hex_digit(int);
typedef void ScanFloat(const char *, double *);
#pragma aux ScanFloat parm [eax] [edx] modify exact [eax edx]
extern ScanFloat *lot7p_float_input_callback;
extern void *_inline_memset(void *, int, unsigned);

/* The table starts with EOF. Character indices wrap at eight bits. */
#define CLASS(c, bit) (lot7p_character_class[(unsigned char)((unsigned)(c) + 1)] & (bit))
#define SPACE(c) CLASS(c, 2)
#define DIGIT(c) CLASS(c, 32)
#define HAS(flag) (in->flags & (flag))

/* The variadic arguments are raw Watcom pointer slots. Select a slot
   by distance before interpreting its pointer for the conversion.
   A 16:32 pointer occupies two four-byte slots. */
typedef union {
    void *p;
    char *text;
    unsigned short *wide;
    short *short_value;
    int *integer;
    long *long_value;
    float *real;
    double *extended;
} NearSlot;

typedef union {
    void __far *p;
    char __far *text;
    unsigned short __far *wide;
    short __far *short_value;
    int __far *integer;
    long __far *long_value;
    float __far *real;
    double __far *extended;
} FarSlot;

typedef char scan_slot_widths[(sizeof(NearSlot) == 4 && sizeof(FarSlot) == 6 &&
    sizeof(unsigned short) == 2 && sizeof(unsigned) == 4 && sizeof(long) == 4 &&
    sizeof(float) == 4 && sizeof(double) == 8) ? 1 : -1];

#define SLOT(type) ((sizeof(type) + 3) & ~3)
#define ARG(type) (*(type *)((*args += SLOT(type)) - SLOT(type)))
#define GET_PTR(type, dest) do { \
    if (HAS(FAR_PTR)) \
        dest = (type __far *)ARG(FarSlot).p; \
    else if (HAS(NEAR_PTR)) \
        dest = (type __near *)ARG(NearSlot).p; \
    else \
        dest = (type *)ARG(NearSlot).p; \
} while (0)

#define cget(in) ((in)->read_byte(in))
#define uncget(c,in) ((in)->unread_byte(c,in))

#pragma aux lot7p_scan_read_limited parm [eax] value [eax] modify exact [eax]
#pragma aux lot7p_scan_decode_hex_digit parm [eax] value [eax] modify exact [eax]

#pragma aux lot7p_scan_characters parm [eax] [edx] value [eax] modify exact [eax edx]
int lot7p_scan_characters(Input *in, char **args)
{
    char __far *p;
    int c, width, n;
    if (HAS(STORE))
        GET_PTR(char, p);
    width = in->conversion_limit;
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
                p = (char __far *)((unsigned short __far *)p + 1);
            } else
                *p++ = c;
        }
    }
    return n;
}

#pragma aux lot7p_scan_word parm [eax] [edx] value [eax] modify exact [eax edx]
int lot7p_scan_word(Input *in, char **args)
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
        if (in->conversion_limit--) {
            do {
                ++n;
                if (HAS(STORE)) {
                    if (size == 1)
                        *p = c;
                    else
                        *(unsigned short __far *)p = c;
                    p += size;
                }
                c = lot7p_scan_read_limited(in);
                if (c == -1)
                    goto done;
            } while (!SPACE(c));
        }
        uncget(c, in);
    }
done:
    if (HAS(STORE)) {
        if (size == 1)
            *p = 0;
        else
            *(unsigned short __far *)p = 0;
    }
    return n;
}

#pragma aux lot7p_scan_position parm [eax] [edx] [ebx] modify exact [eax edx ebx]
void lot7p_scan_position(Input *in, char **args, unsigned count)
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

#pragma aux lot7p_scan_make_set parm [eax] [edx] value [eax] modify exact [eax edx]
const unsigned char *lot7p_scan_make_set(const unsigned char *p, unsigned char *set)
{
    int c;
    _inline_memset(set, 0, 32);
    c = *p++;
    if (c) {
        do {
            set[c >> 3] |= lot7p_scan_masks[c & 7];
            c = *p;
            if (!c)
                break;
            ++p;
        } while (c != ']');
    }
    return p;
}

#pragma aux lot7p_scan_set parm [eax] [edx] [ebx] value [eax] modify exact [eax edx ebx]
int lot7p_scan_set(Input *in, char **args, const unsigned char **format)
{
    unsigned char set[32];
    int c, invert, n;
    unsigned width;
    char __far *p;

    invert = **format == '^';
    if (invert)
        ++*format;
    *format = lot7p_scan_make_set(*format, set);
    if (HAS(STORE))
        GET_PTR(char, p);
    width = in->conversion_limit;
    n = 0;
    while (width > 0) {
        c = cget(in);
        if (HAS(AT_END))
            break;
        if ((((int)set[c >> 3] & (int)lot7p_scan_masks[c & 7]) == 0) != invert) {
            uncget(c, in);
            break;
        }
        ++n;
        --width;
        if (HAS(STORE))
            *p++ = c;
    }
    if (HAS(STORE))
        *p = 0;
    return n;
}

#pragma aux lot7p_scan_number parm [eax] [edx] value [eax] modify exact [eax edx]
typedef union {
    unsigned raw;
    struct { unsigned short low, high; } word;
    unsigned char byte[4];
} FixedPoint;

int lot7p_scan_number(Input *in, char **args)
{
    int n, prefix;
    FixedPoint fixed;
    char *p;
    double value;
    /* The library assumes a token of at most 79 bytes plus NUL. */
    char buffer[80];
    int c, found;
    float __far *out;
    char *next;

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
    if (in->conversion_limit-- == 0)
        goto unget;
    if (c == '+' || c == '-') {
        *next++ = c;
        ++prefix;
        if ((c = lot7p_scan_read_limited(in)) == -1)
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
            if ((c = lot7p_scan_read_limited(in)) == -1)
                goto done;
        } while (DIGIT(c));
    }

    if (c == '.') {
        *next++ = c;
        if ((c = lot7p_scan_read_limited(in)) == -1)
            goto done;
        if (!found && !DIGIT(c))
            goto unget;
        ++n;
        while (DIGIT(c)) {
            ++n;
            *next++ = c;
            if ((c = lot7p_scan_read_limited(in)) == -1)
                break;
        }
        if (HAS(SHORT_ARG)) {
            /* %hf builds a 16.16 value. Fold the fractional digits
             * from right to left with the next digit above bit 15. */
            FixedPoint fraction;
            fraction.raw = 0;
            p = next;
            while (*--p != '.') {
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
        if ((c = lot7p_scan_read_limited(in)) == -1)
            goto done;
        if (c == '+' || c == '-') {
            ++n;
            *next++ = c;
            if ((c = lot7p_scan_read_limited(in)) == -1)
                goto done;
        }
        if (!DIGIT(c)) {
            n = 0;
        } else {
            do {
                ++n;
                *next++ = c;
                if ((c = lot7p_scan_read_limited(in)) == -1)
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
                if (buffer[0] == '-')
                    fixed.raw = -fixed.raw;
            } else
                lot7p_float_input_callback(buffer, &value);
        }
    } else {
        value = 0.0;
    }
    if (HAS(STORE)) {
        GET_PTR(float, out);
        /* The old %hf path copies the entire 16.16 slot even when
           conversion failed before it was filled. Only use a successful
           result. The other failure paths store floating zero. */
        if (HAS(SHORT_ARG))
            *(FixedPoint __far *)out = fixed;
        else if (HAS(LONG_ARG) || HAS(EXTENDED))
            *(double __far *)out = value;
        else
            *out = (float)value;
    }
    return n;
}

#pragma aux lot7p_scan_integer parm [eax] [edx] [ebx] [ecx] value [eax] modify exact [eax edx ebx ecx]
int lot7p_scan_integer(Input *in, char **args, int base, int allow_sign)
{
    unsigned long value = 0;
    int prefix, n, c, digit;
    /* The original compares the scratch word even on EOF and zero width.
       Use addressable unsigned storage with no trap representation on
       Watcom 386. On those paths value is zero for either sign. */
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
    if (in->conversion_limit-- == 0)
        goto unget;

    sign[0] = '+';
    if (allow_sign && (c == '+' || c == '-')) {
        ++prefix;
        sign[0] = c;
        if ((c = lot7p_scan_read_limited(in)) == -1)
            goto done;
    }

    if (base == 0) {
        if (c == '0') {
            n = 1;
            if ((c = lot7p_scan_read_limited(in)) == -1)
                goto done;
            if (c == 'x' || c == 'X') {
                n = 0;
                ++prefix;
                c = lot7p_scan_read_limited(in);
                ++prefix;
                if (c == -1)
                    goto done;
                base = 16;
            } else
                base = 8;
        } else
            base = 10;
    } else if (base == 16 && c == '0') {
        n = 1;
        if ((c = lot7p_scan_read_limited(in)) == -1)
            goto done;
        if (c == 'x' || c == 'X') {
            n = 0;
            ++prefix;
            c = lot7p_scan_read_limited(in);
            ++prefix;
            if (c == -1)
                goto done;
        }
    }
    for (;;) {
        digit = lot7p_scan_decode_hex_digit(c);
        if (digit >= base)
            break;
        value = value * base + digit;
        ++n;
        if ((c = lot7p_scan_read_limited(in)) == -1)
            goto done;
    }
    /* The segment separator needs bit 7, which the parser clears even for %p. */
    if (c == ':' && HAS(POINTER)) {
        for (;;) {
            ++n;
            if ((c = lot7p_scan_read_limited(in)) == -1)
                goto done;
            digit = lot7p_scan_decode_hex_digit(c);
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
    if (n > 0)
        n += prefix;
    /* Assignment is independent of the conversion count in this runtime. */
    if (HAS(STORE)) {
        GET_PTR(void, p);
        if (HAS(SHORT_ARG))
            *(short __far *)p = value;
        else if (HAS(LONG_ARG))
            *(long __far *)p = value;
        else
            *(int __far *)p = value;
    }
    return n;
}

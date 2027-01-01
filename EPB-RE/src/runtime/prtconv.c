/* Watcom DOS floating print callback. A recognized conversion consumes
 * one eight-byte argument. The destination holds 256 writable bytes.
 * The return value preserves both the text offset and DS. */
#include "prtfmt.h"

extern void format_number(char *, const double *, int, int, int, int, int, int, int);

char __far *print_converter(char *text, char **arg, Format *fmt)
{
    char __far *out = text;
    unsigned char code;
    int exponent;
    double value;
    fmt->count = 0;
    code = fmt->conversion;
    exponent = 0;
    switch (code) {
    case 'g':
    case 'G':
        if (fmt->precision == 0)
            fmt->precision = 1;
        code -= 2;
    case 'e':
    case 'E':
        exponent = 1;
    case 'f':
    case 'F':
        *arg += sizeof(double);
        value = *(const double *)(*arg - sizeof(double));
        if (fmt->precision == -1)
            fmt->precision = 6;
        format_number(text, &value, fmt->precision, 0, 255, exponent, 3, code,
                      (int)(unsigned char)(fmt->conversion & 0x5f));
        if ((int)*text == '*')
            fmt->fill = '*';
        text[255] = 0;
        while ((int)*text == ' ')
            text++;
        trim_fraction(text, fmt);
        out = text;
        fmt->precision = -1;
    }
    return out;
}

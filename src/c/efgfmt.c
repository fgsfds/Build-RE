/* Watcom DOS runtime adapted from Deer-RE 0562f2d. See docs/C-RESTORATION-PROGRESS.md. */
#include "rtput.h"

extern void _FtoS(char *, const double *, int, char, int, int, int, char, char);
#ifdef RELEASE_EU
extern int __HasLeadingZero(const double *);
#endif
static void forcedecpt(char *, FormatState *);

char __far *_EFG_Format(char *buffer, char **args, FormatState *format)
{
    char __far *result = buffer;
    unsigned char letter;
    int scientific;
    double value;

    format->precision_zeros = 0;
    letter = format->conversion;
    scientific = 0;
    switch (letter) {
    case 'g':
    case 'G':
        if (format->length == 0)
            format->length = 1;
        letter -= 'g' - 'e';
        /* fall through */
    case 'e':
    case 'E':
        scientific = 1;
        /* fall through */
    case 'f':
    case 'F':
        /* The variadic cursor points at a packed DOS stack argument. */
        *args += sizeof(double);
        value = ((double *)*args)[-1];
#ifdef RELEASE_EU
        if (format->length > 1 && __HasLeadingZero(&value) &&
                (FORMAT_BYTE(format->conversion) == 'g' || FORMAT_BYTE(format->conversion) == 'G'))
            --format->length;
        else
#endif
        if (format->length == -1)
            format->length = 6;
        _FtoS(buffer, &value, format->length, 0, 39, scientific, 3,
              letter, format->conversion & 0x5f);
        if (FORMAT_BYTE(*buffer) == '*')
            format->pad = '*';
        buffer[39] = 0;
        while (FORMAT_BYTE(*buffer) == ' ')
            ++buffer;
        forcedecpt(buffer, format);
        result = buffer;
        format->length = -1;
    }
    return result;
}

static void forcedecpt(char *p, FormatState *fmt)
{
    char *suffix;

    /* Alternate form retains the decimal point and trailing zeros. */
    if (FORMAT_BYTE((unsigned char)(fmt->flags & 1)))
        return;
    while (*p && FORMAT_BYTE(*p) != 'e' && FORMAT_BYTE(*p) != 'E')
        ++p;
    /* Strip padding before the exponent, then copy the suffix in place. */
    suffix = p;
    --p;
    if (FORMAT_BYTE(fmt->conversion) == 'G' || FORMAT_BYTE(fmt->conversion) == 'g')
        while (FORMAT_BYTE(*p) == '0')
            --p;
    if (FORMAT_BYTE(*p) != '.')
        ++p;
    while ((*p++ = *suffix++) != 0)
        ;
}

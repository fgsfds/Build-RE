#include "rtcvt.h"
#include "rtput.h"

extern int __HasLeadingZero(const double *);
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
        if (format->length > 1 && __HasLeadingZero(&value) &&
                ((int)format->conversion == 'g' || (int)format->conversion == 'G'))
            --format->length;
        else if (format->length == -1)
            format->length = 6;
        _FtoS(buffer, &value, format->length, 0, 39, scientific, 3,
              letter, format->conversion & 0x5f);
        if ((int)*buffer == '*')
            format->pad = '*';
        buffer[39] = 0;
        while ((int)*buffer == ' ')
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
    if ((int)(unsigned char)(fmt->flags & 1))
        return;
    while (*p && (int)*p != 'e' && (int)*p != 'E')
        ++p;
    /* Strip padding before the exponent, then copy the suffix in place. */
    suffix = p;
    --p;
    if ((int)fmt->conversion == 'G' || (int)fmt->conversion == 'g')
        while ((int)*p == '0')
            --p;
    if ((int)*p != '.')
        ++p;
    while ((*p++ = *suffix++) != 0)
        ;
}

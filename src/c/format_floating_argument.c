#include "fmtstate.h"

/* Keep the conversion letter in CH across the switch. This identity
   binds the register without emitting an instruction. */
unsigned char mode_ch(unsigned char);
#pragma aux mode_ch = parm [ch] value [ch] modify exact []

extern void lot7p_float_to_text(char *, const double *, unsigned long, int, int, int, int, int, int);
extern void lot7p_copy_floating_result(char *, struct lot7p_output_state *);

typedef char lot7p_float_args[sizeof(double) == 8 && sizeof(char __far *) == 6 ? 1 : -1];

char __far *lot7p_format_floating_argument(char *buffer, char **args,
                                            struct lot7p_output_state *format)
{
    char __far *result = buffer;
    unsigned char letter;
    int scientific;
    double value;

    format->precision_zeros = scientific = 0;
    letter = mode_ch(format->conversion);
    switch (letter) {
    case 'g':
    case 'G':
        if (format->precision == 0)
            format->precision = 1;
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
        if (format->precision == 0xffffffffUL)
            format->precision = 6;
        lot7p_float_to_text(buffer, &value, format->precision, 0, 39, scientific, 3,
                           letter, format->conversion & 0x5f);
        if (*buffer == '*')
            format->padding = '*';
        buffer[39] = 0;
        while (*buffer == ' ')
            ++buffer;
        lot7p_copy_floating_result(buffer, format);
        result = buffer;
        format->precision = 0xffffffffUL;
    }
    return result;
}

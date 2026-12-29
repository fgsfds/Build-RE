#include "fmtstate.h"

extern void lot7p_format_fixed_point(char *, unsigned long, struct lot7p_output_state *);
#pragma aux lot7p_format_fixed_point parm [eax] [edx] [ebx] modify exact [eax ebx edx]
extern char __far *lot7p_dispatch_floating_output(char *, char **, struct lot7p_output_state *);
#pragma aux lot7p_dispatch_floating_output parm [eax] [edx] [ebx] modify exact [eax ebx edx]
extern char *lot7p_signed_long_to_string(unsigned long, char *, unsigned);
#pragma aux lot7p_signed_long_to_string parm [eax] [edx] [ebx] value [eax] modify exact [eax ebx edx]
extern char *lot7p_signed_integer_to_string(unsigned long, char *, unsigned);
#pragma aux lot7p_signed_integer_to_string parm [eax] [edx] [ebx] value [eax] modify exact [eax ebx edx]
extern char *lot7p_unsigned_long_to_string(unsigned long, char *, unsigned);
#pragma aux lot7p_unsigned_long_to_string parm [eax] [edx] [ebx] value [eax] modify exact [eax ebx edx]
extern unsigned lot7p_far_string_length(const char __far *, unsigned);
#pragma aux lot7p_far_string_length modify exact [eax ebx edx]
extern unsigned lot7p_wide_string_length(const unsigned short __far *, unsigned);
#pragma aux lot7p_wide_string_length modify exact [eax ebx edx]
extern void lot7p_format_uppercase(unsigned char *);
#pragma aux lot7p_format_uppercase parm [eax] modify exact [eax]
extern void lot7p_format_hex_field(unsigned long, char *, int);
#pragma aux lot7p_format_hex_field parm [eax] [edx] [ebx] modify exact [eax edx ebx]
const unsigned char __far *lot7p_format_value(char *, char **, struct lot7p_output_state *);
#pragma aux lot7p_format_value parm [eax] [edx] [ebx] modify exact [eax edx ebx]

/* The variadic cursor advances in 32-bit slots, including for promoted
   short and character arguments. A far string pointer consumes two slots. */
#define NEXT(type) (*arguments += 4, *(type *)(*arguments - 4))
#define FAR_STRING() (*arguments += 8, *(char __far **)(*arguments - 8))

const unsigned char __far *lot7p_format_value(char *buffer, char **arguments,
                                             struct lot7p_output_state *state)
{
    int numeric;
    int base;
    unsigned long magnitude;
    unsigned long offset;
    char __far *data;
    int length;

    /* Precision starts as the parser's limit. On return it is the number
       of characters the output driver should consume from data. */
    data = buffer;
    state->precision_zeros = 0;
    numeric = 1;
    switch (state->conversion) {
    case 'u':
    case 'o':
    case 'X':
    case 'x':
        if (state->flags & 0x20)
            magnitude = NEXT(unsigned long);
        else if (state->flags & 0x10)
            magnitude = NEXT(unsigned short);
        else
            magnitude = NEXT(unsigned);
        state->flags &= ~6;
        /* fall through */
    case 'd':
    case 'i':
        if (state->precision != 0xffffffffUL)
            state->padding = ' ';
        break;
    }
    base = 10;
    switch (state->conversion) {
    case 'f':
    case 'F':
        if (state->flags & 0x10) {
            lot7p_format_fixed_point(buffer, NEXT(unsigned long), state);
            data = buffer;
            length = lot7p_far_string_length(data, -1);
            break;
        }
        /* fall through */
    case 'e':
    case 'E':
    case 'g':
    case 'G':
        data = lot7p_dispatch_floating_output(buffer, arguments, state);
        length = lot7p_far_string_length(data, -1);
        break;
    case 'o': {
        int radix = 8;
        if (state->flags & 1)
            *buffer++ = '0';
        lot7p_signed_long_to_string(magnitude, buffer, radix);
        if (!state->precision && *buffer == '0')
            *data = 0;
        length = lot7p_far_string_length(data, -1);
        break;
    }
    case 'd':
    case 'i':
        if (state->flags & 0x20)
            lot7p_signed_long_to_string(NEXT(long), buffer, base);
        else if (state->flags & 0x10)
            lot7p_signed_long_to_string(NEXT(short), buffer, base);
        else
            lot7p_signed_integer_to_string(NEXT(int), buffer, base);
        if (!state->precision && *buffer == '0')
            *data = 0;
        length = lot7p_far_string_length(data, -1);
        break;
    case 's':
    case 'S':
        if (state->flags & 0x80)
            data = FAR_STRING();
        else if (state->flags & 0x40)
            data = NEXT(char __near *);
        else
            data = NEXT(char *);
        state->flags &= ~6;
        numeric = 0;
        /* Uppercase S carries a leading byte or word count. */
        if (state->conversion == 'S') {
            if (state->flags & 0x20) {
                length = *(unsigned short __far *)data;
                data += 2;
            } else {
                length = (unsigned char)*data++;
            }
        } else if (state->flags & 0x20) {
            length = lot7p_wide_string_length((const unsigned short __far *)data, state->precision);
        } else {
            length = lot7p_far_string_length(data, state->precision);
        }
        break;
    case 'x':
    case 'X':
        if ((state->flags & 1) && magnitude != 0) {
            state->prefix[0] = '0';
            state->prefix[1] = state->conversion;
            state->prefix[2] = 0;
        }
        base = 16;
        /* fall through */
    case 'u':
        lot7p_unsigned_long_to_string(magnitude, buffer, base);
        if (state->conversion == 'X')
            lot7p_format_uppercase((unsigned char *)buffer);
        if (!state->precision && *buffer == '0')
            *data = 0;
        length = lot7p_far_string_length(data, -1);
        break;
    case 'P':
    case 'p':
        if (!state->width) {
            if (state->flags & 0x80)
                state->width = 13;
            else
                state->width = 8;
        }
        state->flags &= ~6;
        offset = NEXT(unsigned long);
        if (state->flags & 0x80) {
            lot7p_format_hex_field(NEXT(unsigned) & 0xffff, buffer, 4);
            buffer[4] = ':';
            lot7p_format_hex_field(offset, buffer + 5, 8);
        } else {
            lot7p_format_hex_field(offset, buffer, 8);
        }
        if (state->conversion == 'P')
            lot7p_format_uppercase((unsigned char *)buffer);
        length = lot7p_far_string_length(data, -1);
        break;
    case 'c':
        *buffer = NEXT(char);
        buffer[1] = 0;
        length = state->precision = 1;
        numeric = 0;
        state->flags &= ~6;
        break;
    default:
        state->width = 0;
        *buffer = state->conversion;
        buffer[1] = 0;
        numeric = 0;
        length = state->precision = 1;
        state->flags &= ~6;
        break;
    }
    if (numeric) {
        if (*data == '-') {
            ++data;
            state->prefix[0] = '-';
            --length;
            state->prefix[1] = 0;
        } else if (state->flags & 2) {
            state->prefix[0] = ' ';
            state->prefix[1] = 0;
        } else if (state->flags & 4) {
            state->prefix[0] = '+';
            state->prefix[1] = 0;
        }
        if (length > (long)state->precision)
            state->precision = length;
        else
            state->precision_zeros = state->precision - length;
    }
    if (state->padding == '*') {
        state->prefix[0] = 0;
        state->flags &= ~6;
    }
    if ((state->precision == 0xffffffffUL || length < (long)state->precision) &&
        state->conversion != 'c')
        state->precision = length;
    state->width -= lot7p_far_string_length((const char *)state->prefix, -1)
                    + state->precision + state->precision_zeros;
    return (const unsigned char __far *)data;
}

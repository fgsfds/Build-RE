#include "formatcb.h"
#include "fmtstate.h"

extern const unsigned char *lot7p_format_parse_specifier(
    const unsigned char *, char **, struct lot7p_output_state *);
#pragma aux lot7p_format_parse_specifier parm [eax] [edx] [ebx] value [eax] modify exact [eax edx ebx]
extern const unsigned char __far *lot7p_format_value(
    char *, char **, struct lot7p_output_state *);
#pragma aux lot7p_format_value parm [eax] [edx] [ebx] modify exact [eax edx ebx]
#pragma aux lot7p_format_output parm [eax] [edx] [ebx] [ecx] value [eax] modify exact [eax edx ebx ecx]

/* The %n destination follows the length and pointer-size modifiers.
   A six-byte far pointer occupies two four-byte slots on the DOS stack.
   Keep the explicit near case separate from the default model. */
#define STORE_COUNT(type)                                                   \
    do {                                                                    \
        if (state.flags & 0x80) {                                           \
            *arguments += 8;                                                \
            **(type __far **)(*arguments - 8) = (type)state.count;          \
        } else if (state.flags & 0x40) {                                    \
            *arguments += 4;                                                \
            **(type __near **)(*arguments - 4) = (type)state.count;         \
        } else {                                                            \
            *arguments += 4;                                                \
            **(type **)(*arguments - 4) = (type)state.count;                \
        }                                                                   \
    } while (0)

int lot7p_format_output(void *connection, const char *pattern, char **arguments,
                        lot7p_format_callback emit)
{
    char buffer[40];
    struct lot7p_output_state state;
    const char *format;
    const unsigned char *prefix;
    int value;
    const unsigned char __far *data;

    state.output.stream = connection;
    format = pattern;
    state.flags = 0;
    state.count = 0;
    while (*format) {
        if (*format != '%') {
            emit(&state, (unsigned char)*format++);
            continue;
        }
        format = (const char *)lot7p_format_parse_specifier(
            (const unsigned char *)format + 1, arguments, &state);
        state.conversion = *format++;
        if (!state.conversion)
            break;
        if (state.conversion == 'n') {
            if (state.flags & 0x20) {
                STORE_COUNT(long);
            } else if (state.flags & 0x10) {
                STORE_COUNT(short);
            } else {
                STORE_COUNT(int);
            }
            continue;
        }

        data = lot7p_format_value(buffer, arguments, &state);
        if (!(state.flags & 8) && state.padding == ' ')
            while ((long)--state.width >= 0)
                emit(&state, state.padding);
        prefix = state.prefix;
        while (*prefix) {
            value = *prefix++;
            emit(&state, value);
        }
        while (state.precision_zeros--)
            emit(&state, '0');
        if (!(state.flags & 8) && state.padding != ' ')
            while ((long)--state.width >= 0)
                emit(&state, state.padding);
        if (state.conversion == 's' || state.conversion == 'S') {
            if (state.flags & 0x20) {
                /* The byte output path takes the low byte of each wide unit. */
                while (state.precision--) {
                    emit(&state, *data);
                    data += 2;
                }
            } else {
                while (state.precision--)
                    emit(&state, *data++);
            }
        } else {
            while (state.precision--)
                emit(&state, *data++);
        }
        if ((state.flags & 8) && (long)state.width > 0)
            while (state.width--)
                emit(&state, ' ');
    }
    return (int)state.count;
}

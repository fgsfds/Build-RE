#include "scanctx.h"
extern int lot7p_scan_string_read_byte(struct lot7p_scan_state *);
extern void lot7p_scan_string_unread_byte(int, struct lot7p_scan_state *);
extern int lot7p_scan_formatted_input(struct lot7p_scan_state *, const unsigned char *, char **);
int lot7p_scan_string_variadic(const char *source, const char *format, void *arguments)
{
    /* The scanner clears its end bit in assembly before the first callback.
       Each directive initializes the rest of the conversion flags and width. */
    struct lot7p_scan_state state;
    state.read_byte = lot7p_scan_string_read_byte;
    state.cursor = (const unsigned char *)source;
    state.unread_byte = lot7p_scan_string_unread_byte;
    return lot7p_scan_formatted_input(&state, (const unsigned char *)format, arguments);
}

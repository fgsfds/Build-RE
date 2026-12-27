#include "scanctx.h"

extern const unsigned char lot7p_character_class[257];
#define SPACE(c) (lot7p_character_class[(unsigned char)((unsigned)(c) + 1)] & 2)
#define HAS(flag) (in->flags & (flag))
enum { STORE = 1, AT_END = 2 };

extern const unsigned char *lot7p_scan_parse_specifier(const unsigned char *, struct lot7p_scan_state *);
extern unsigned lot7p_scan_skip_whitespace(struct lot7p_scan_state *);
extern int lot7p_scan_characters(struct lot7p_scan_state *, char **);
extern int lot7p_scan_word(struct lot7p_scan_state *, char **);
extern void lot7p_scan_position(struct lot7p_scan_state *, char **, unsigned);
extern int lot7p_scan_set(struct lot7p_scan_state *, char **, const unsigned char **);
extern int lot7p_scan_number(struct lot7p_scan_state *, char **);
extern int lot7p_scan_integer(struct lot7p_scan_state *, char **, int, int);

/* Only the end bit is live before the first conversion. The caller
   leaves the flags byte uninitialized. Keep its first read in assembly. */
extern struct lot7p_scan_state *clear_scan_end(struct lot7p_scan_state *);
#pragma aux clear_scan_end = "and byte ptr [esi+10h],0fdh" parm [esi] value [esi] modify exact []

int lot7p_scan_formatted_input(struct lot7p_scan_state *in, const unsigned char *format, char **args)
{
    unsigned count, items;
    int ch, c, n;
    in = clear_scan_end(in);
    items = 0;
    count = 0;
    while ((ch = *format++) != 0) {
        if (SPACE(ch)) {
            count += lot7p_scan_skip_whitespace(in);
        } else if (ch != '%') {
            c = in->read_byte(in);
            if (c != ch) {
                if (!HAS(AT_END))
                    in->unread_byte(c, in);
                break;
            }
            ++count;
        } else {
            format = lot7p_scan_parse_specifier(format, in);
            ch = *format;
            if (ch)
                ++format;
            switch (ch) {
            case 'd':
                n = lot7p_scan_integer(in, args, 10, 1);
                goto match;
            case 'i':
                n = lot7p_scan_integer(in, args, 0, 1);
                goto match;
            case 'o':
                n = lot7p_scan_integer(in, args, 8, 1);
                goto match;
            case 'u':
                n = lot7p_scan_integer(in, args, 10, 0);
                goto match;
            case 'x':
            case 'X':
            case 'p':
                n = lot7p_scan_integer(in, args, 16, 1);
                goto match;
            case 'e':
            case 'E':
            case 'f':
            case 'g':
            case 'G':
                n = lot7p_scan_number(in, args);
                goto match;
            case 's':
                n = lot7p_scan_word(in, args);
                goto match;
            case '[':
                n = lot7p_scan_set(in, args, &format);
                goto match;
            case 'c':
                n = lot7p_scan_characters(in, args);
match:
                if (n <= 0)
                    goto done;
                count += n;
                if (HAS(STORE))
                    ++items;
                break;
            case 'n':
                lot7p_scan_position(in, args, count);
                break;
            case '%':
                c = in->read_byte(in);
                if (c != ch) {
                    if (!HAS(AT_END))
                        in->unread_byte(c, in);
                    goto done;
                }
                /* This library does not count the escaped percent. */
                break;
            }
        }
        if (HAS(AT_END)) {
            /* A trailing %n still reports the final input position. */
            if (*format == '%') {
                ++format;
                format = lot7p_scan_parse_specifier(format, in);
                if (*format == 'n')
                    lot7p_scan_position(in, args, count);
            }
            break;
        }
    }
done:
    if (!items && HAS(AT_END))
        return -1;
    return (int)items;
}

/* Watcom runtime adapted from Deer-RE 1a00edd.
 * See docs/C-RESTORATION-PROGRESS.md. */
static char *nexttok = 0;
extern const unsigned char _Bits[];
extern void __setbits(unsigned char *, const unsigned char *);
#pragma aux __setbits modify exact [eax edx];

#define is_delimiter(c) (map[(c) >> 3] & _Bits[(c) & 7])

/* After leading delimiters, EAX is the cursor and EDX holds the byte.
 * The lookup loads only DL or CL and masks off the unused high bits. */
extern unsigned edx_from_dl(unsigned char);
#pragma aux edx_from_dl = parm [dl] value [edx] modify exact [];
extern unsigned int_in_edx(unsigned);
#pragma aux int_in_edx = parm [edx] value [edx] modify exact [];
extern unsigned int_in_ecx(unsigned);
#pragma aux int_in_ecx = parm [ecx] value [ecx] modify exact [];
extern unsigned ch_in_edx(void);
#pragma aux ch_in_edx = value [edx] modify exact [];
extern unsigned ecx_from_cl(unsigned char);
#pragma aux ecx_from_cl = parm [cl] value [ecx] modify exact [];
extern char *cursor_from_eax(void);
#pragma aux cursor_from_eax = value [eax] modify exact [];
extern void set_cursor_in_eax(char *);
#pragma aux set_cursor_in_eax = parm [eax] modify exact [];
extern void consume_edx(unsigned);
#pragma aux consume_edx = parm [edx] modify exact [];

char *strtok(char *text, const unsigned char *delimiters)
{
    unsigned char map[32];
    unsigned ch;
    union { unsigned word; unsigned char byte[4]; } current;
    char *token = text;

    if (!token) {
        token = nexttok;
        if (!token)
            goto exit;
    }
    __setbits(map, delimiters);
    goto leading_check;
    do {
        if (!is_delimiter(ch))
            break;
        ++token;
leading_check:
        ch = (unsigned char)*token;
    } while (ch);
    if (!ch)
        goto exit;
    set_cursor_in_eax(token);
    goto token_check;
    do {
        unsigned slot = int_in_ecx(ch_in_edx() >> 3);
        unsigned found = ecx_from_cl(map[slot]);
        unsigned bit = int_in_edx(ch_in_edx() & 7);
        found = int_in_ecx(found & 0xff);
        if (!(found & (edx_from_dl(_Bits[bit]) & 0xff)))
            goto advance;
        *cursor_from_eax() = 0;
        set_cursor_in_eax(cursor_from_eax() + 1);
        nexttok = cursor_from_eax();
        goto done;
advance:
        set_cursor_in_eax(cursor_from_eax() + 1);
token_check:
        current.word = int_in_edx(0);
        current.byte[0] = *cursor_from_eax();
        consume_edx(int_in_edx(current.word));
    } while (ch_in_edx());
    nexttok = 0;
done:
    set_cursor_in_eax(token);
exit:
    /* The null continuation leaves the null argument in EAX. Exhausting
     * the input in the leading loop leaves the zero byte there instead. */
    return cursor_from_eax();
}

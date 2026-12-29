/* Watcom DOS runtime adapted from Deer-RE 1a00edd and its Fate-RE sources.
 * See docs/C-RESTORATION-PROGRESS.md for release differences. */
#include "rtstream.h"

#ifdef RELEASE_EU
extern int in_eax(int);
#pragma aux in_eax = parm nomemory [eax] value [eax] modify exact [];
#else
extern unsigned final_flags(unsigned);
#pragma aux final_flags = parm [esi] value [esi] modify exact [];
#endif

extern int fgetc(RuntimeStream *);

char *fgets(char *text, int size, RuntimeStream *stream)
{
    char *p;
    /* The original reads this slot after the loop. A size of at least
     * two is required. The sole game caller supplies 80 in every build. */
    int ch;
    unsigned saved = stream->flags.word & 0x30;
    stream->flags.word &= ~0x30;
    p = text;
    while (--size > 0) {
        ch = fgetc(stream);
        if (ch == -1)
            break;
#ifdef RELEASE_EU
        if (in_eax(*p++ = ch) == '\n')
#else
        if ((*p++ = ch) == '\n')
#endif
            break;
    }
    if (ch == -1 && (p == text || (stream->flags.word & 0x20)))
        text = 0;
    else
        *p = 0;
#ifdef RELEASE_EU
    stream->flags.word |= saved;
#else
    stream->flags.word = final_flags(stream->flags.word) | saved;
#endif
    return text;
}

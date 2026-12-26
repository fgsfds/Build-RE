#include "rtstream.h"

extern int in_eax(int);
#pragma aux in_eax = parm nomemory [eax] value [eax] modify exact [];

extern int fgetc(RuntimeStream *);

char *fgets(char *text, int size, RuntimeStream *stream)
{
    char *p;
    /* The original reads this slot after the loop. A size of at least
     * two is required for the first fgetc to initialize it. */
    int ch;
    unsigned saved = stream->flags.word & 0x30;
    stream->flags.word &= ~0x30;
    p = text;
    while (--size > 0) {
        ch = fgetc(stream);
        if (ch == -1)
            break;
        if (in_eax(*p++ = ch) == '\n')
            break;
    }
    if (ch == -1 && (p == text || (stream->flags.word & 0x20)))
        text = 0;
    else
        *p = 0;
    stream->flags.word |= saved;
    return text;
}

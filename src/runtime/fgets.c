#include "crtstrm.h"

extern int in_eax(int);
#pragma aux in_eax = parm nomemory [eax] value [eax] modify exact [];

extern int fgetc(Stream *);

char *fgets(char *text, int size, Stream *stream)
{
    char *p;
    /* The original reads this slot after the loop. The two linked
     * callers supply 81 (SoundScape) and 80 (GUS MIDI). Like the DOS
     * routine, this entry requires size >= 2 to initialize ch. */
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

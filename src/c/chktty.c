/* Watcom DOS runtime adapted from Deer-RE 3ce42f6. See docs/C-RESTORATION-PROGRESS.md. */
#include "rtstream.h"

extern int isatty(int);

void __chktty(RuntimeStream *stream)
{
    if (!(stream->flags.bytes[1] & 0x20) && isatty(stream->descriptor)) {
        stream->flags.bytes[1] |= 0x20;
        if (!(stream->flags.bytes[1] & 7))
            stream->flags.bytes[1] |= 2;
    }
}

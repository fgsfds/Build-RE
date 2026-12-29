/* Watcom DOS runtime adapted from Deer-RE 1a00edd and its Fate-RE sources.
 * See docs/C-RESTORATION-PROGRESS.md for release differences. */
#include "rtstream.h"

extern long tell(int);
#pragma aux tell modify exact [eax];

#ifndef RELEASE_EU
extern long buffered_position(long);
#pragma aux buffered_position = parm [ebx] value [ebx] modify exact [];
#endif

long ftell(RuntimeStream *stream)
{
    long pos = tell(stream->descriptor);
#ifndef RELEASE_EU
    long saved = buffered_position(pos);
#endif
    if (pos == -1)
        return pos;
#ifndef RELEASE_EU
    pos = saved;
#endif
    if (stream->buffered) {
        if (stream->flags.bytes[1] & 0x10)
            pos = (unsigned long)pos + stream->buffered;
        else
            pos = (unsigned long)pos - stream->buffered;
    }
    return pos;
}

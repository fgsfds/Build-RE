#include "rtstream.h"

extern long tell(int);
#pragma aux tell modify exact [eax];

long ftell(RuntimeStream *stream)
{
    long pos = tell(stream->descriptor);
    if (pos == -1)
        return pos;
    if (stream->buffered) {
        if (stream->flags.bytes[1] & 0x10)
            pos += stream->buffered;
        else
            pos -= stream->buffered;
    }
    return pos;
}

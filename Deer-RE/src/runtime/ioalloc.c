#include "rtstream.h"

extern void __chktty(RuntimeStream *);
extern void *malloc(unsigned);

void __ioalloc(RuntimeStream *stream)
{
    __chktty(stream);
    if (!stream->capacity) {
        if (stream->flags.bytes[1] & 2)
            stream->capacity = 134;
        else if (stream->flags.bytes[1] & 4)
            stream->capacity = 1;
        else
            stream->capacity = 4096;
    }
    stream->buffer = malloc(stream->capacity);
    /* Allocation failure selects the one-byte buffer inside the stream. */
    if (!stream->buffer) {
        stream->buffer = stream->inline_buffer;
        stream->capacity = 1;
        stream->flags.bytes[1] &= ~7;
        stream->flags.bytes[1] |= 4;
    } else {
        stream->flags.word |= 8;
    }
    stream->next = stream->buffer;
    stream->buffered = 0;
}

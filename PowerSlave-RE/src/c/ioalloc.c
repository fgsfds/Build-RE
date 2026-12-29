/* Watcom DOS runtime adapted from Deer-RE 1a00edd and its Fate-RE sources.
 * See docs/C-RESTORATION-PROGRESS.md for release differences. */
#include "rtstream.h"

#ifndef RELEASE_EU
extern unsigned char ch_flags(unsigned char);
#pragma aux ch_flags = parm [ch] value [ch] modify exact [];
extern unsigned char cl_flags(unsigned char);
#pragma aux cl_flags = parm [cl] value [cl] modify exact [];
extern void *buffer_in_eax(void *);
#pragma aux buffer_in_eax = parm [eax] value [eax] modify exact [];
#endif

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
#ifdef RELEASE_EU
        stream->buffer = stream->inline_buffer;
        stream->capacity = 1;
        stream->flags.bytes[1] &= ~7;
        stream->flags.bytes[1] |= 4;
#else
        unsigned char flags, flag_copy;
        stream->buffer = buffer_in_eax(stream->inline_buffer);
        stream->capacity = 1;
        /* The unbuffered bit follows the separate clear of the mode bits. */
        flags = cl_flags(stream->flags.bytes[1] & ~7);
        flag_copy = ch_flags(flags);
        ((volatile RuntimeStream *)stream)->flags.bytes[1] = flags;
        stream->flags.bytes[1] = flag_copy | 4;
#endif
    } else {
        stream->flags.word |= 8;
    }
    stream->next = stream->buffer;
    stream->buffered = 0;
}

/* Watcom 10.5 CLIB3R. Adapted from Deer-RE and Fate-RE. */
#include "rtstream.h"

extern void *malloc(unsigned);
extern void free(void *);
extern void *memset(void *, int, unsigned);
extern void __set_errno(int);

Stream *__allocfp(int reserved)
{
    BufferedStream *stream;
    StreamLink *link, *previous;
    unsigned flags;

    link = __ClosedStreams;
    if (link) {
        stream = (BufferedStream *)link->stream;
        flags = stream->state.flags.word;
        __ClosedStreams = link->next;
        flags = (flags & (HEAP_OWNED | STREAM_OPEN)) | STREAM_OPEN;
    } else {
        for (stream = __iob; stream < __iob + STREAM_SLOTS; ++stream) {
            if (!(stream->state.flags.word & STREAM_OPEN)) {
                link = malloc(sizeof(*link));
                if (!link)
                    goto fail;
                flags = STREAM_OPEN;
                goto initialize;
            }
        }
        /* Once the static table fills, the stream immediately follows its link. */
        link = malloc(sizeof(*link) + sizeof(*stream));
        flags = HEAP_OWNED | STREAM_OPEN;
        if (!link)
            goto fail;
        stream = (BufferedStream *)(link + 1);
    }
initialize:
    memset(stream, 0, sizeof(*stream));
    stream->state.flags.word = flags;
    previous = __OpenStreams;
    link->stream = &stream->state;
    __OpenStreams = link;
    link->next = previous;
    return &stream->state;
fail:
    __set_errno(5);
    return 0;
}

/* __freefp keeps the requested stream and the list candidate in
 * separate registers. These constraints emit no instructions. */
extern Stream *listed_stream(Stream *);
#pragma aux listed_stream = parm [ecx] value [ecx] modify exact [];

extern StreamLink *closed_link(StreamLink *);
#pragma aux closed_link = parm [edx] value [edx] modify exact [];

extern StreamLink *allocation(StreamLink *);
#pragma aux allocation = parm [eax] value [eax] modify exact [];

extern Stream *wanted(Stream *);
#pragma aux wanted = parm [ebx] value [ebx] modify exact [];

void __freefp(Stream *incoming)
{
    Stream *stream = wanted(incoming);
    StreamLink **slot;
    StreamLink *link;
    Stream *candidate;
    StreamLink *previous;
    slot = &__OpenStreams;
    for (;;) {
        link = *slot;
        if (!link)
            return;
        candidate = link->stream;
        if (stream == candidate)
            break;
        slot = &link->next;
    }
    stream->flags.bytes[0] = listed_stream(candidate)->flags.bytes[0] | STREAM_OPEN;
    *slot = link->next;
    previous = __ClosedStreams;
    __ClosedStreams = link;
    link->next = previous;
}

void __purgefp(void)
{
    StreamLink *link, *next, *block;
    while ((link = closed_link(__ClosedStreams)) != 0) {
        block = allocation(link);
        next = link->next;
        free(block);
        __ClosedStreams = next;
    }
}

#include "rtstream.h"

extern void *_nmalloc(unsigned);
extern void *malloc(unsigned);
extern void __fatal_runtime_error(const char *, int);

void __InitFiles(void)
{
    RuntimeStream *stream;
    StreamLink *link, *previous;

    /* Set stderr to line-buffered mode before linking the open handles. */
    __iob[2].flags.bytes[1] &= ~7;
    __iob[2].flags.bytes[1] |= 4;
    for (stream = __iob; stream->flags.word; ++stream) {
        link = _nmalloc(sizeof(*link));
        if (!link) {
            link = malloc(sizeof(*link));
            if (!link)
                __fatal_runtime_error("Not enough memory to allocate file structures\r\n", 1);
        }
        previous = __OpenStreams;
        link->stream = stream;
        __OpenStreams = link;
        link->next = previous;
    }
    __ClosedStreams = 0;
}

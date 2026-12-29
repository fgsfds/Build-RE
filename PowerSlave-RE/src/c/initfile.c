/* Watcom DOS runtime adapted from Deer-RE e6ace45. See docs/C-RESTORATION-PROGRESS.md. */
#include "rtstream.h"

#ifdef RELEASE_EU
#define allocation_error(s) (s)
#define first_open(p) (p)
#else
extern const char *allocation_error(const char *);
#pragma aux allocation_error = "" parm nomemory [eax] value [eax] modify exact [];
extern StreamLink *first_open(StreamLink *);
#pragma aux first_open = "" parm nomemory [edx] value [edx] modify exact [];
#endif

extern void *_nmalloc(unsigned);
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
            /* Both allocation attempts reach the near heap. */
            link = _nmalloc(sizeof(*link));
            if (!link)
                __fatal_runtime_error(allocation_error(
                    "Not enough memory to allocate file structures\r\n"), 1);
        }
        previous = first_open(__OpenStreams);
        link->stream = stream;
        __OpenStreams = link;
        link->next = previous;
    }
    __ClosedStreams = 0;
}

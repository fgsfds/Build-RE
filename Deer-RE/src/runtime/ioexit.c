/* Adapted from Fate-RE for Deer's CLIB3R. See README.md. */
#include "rtstream.h"

static int docloseall(unsigned);

void __full_io_exit(void)
{
    docloseall(0);
    __purgefp();
}

int fcloseall(void)
{
    return docloseall(STANDARD_STREAMS);
}

static int docloseall(unsigned first)
{
    RuntimeStream *limit = &__iob[first];
    StreamLink *link, *next;
    int count = 0;

    for (link = __OpenStreams; link; link = next) {
        RuntimeStream *stream;
        int close_descriptor;

        next = link->next;
        stream = link->stream;
        close_descriptor = 1;
        /* Heap streams and temporary files always close. On exit, release
         * ordinary standard streams but leave their DOS handles open. */
        if (!(stream->flags.bytes[1] & 0x40) && !(stream->flags.bytes[1] & 8)) {
            if ((unsigned)stream < (unsigned)limit)
                continue;
            if ((unsigned)stream < (unsigned)&__iob[STANDARD_STREAMS])
                close_descriptor = 0;
        }
        __shutdown_stream(stream, close_descriptor);
        ++count;
    }
    return count;
}

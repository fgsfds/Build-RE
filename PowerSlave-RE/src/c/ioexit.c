/* Watcom DOS streams adapted from Deer-RE 15ef119 and its Fate-RE sources.
 * See docs/C-RESTORATION-PROGRESS.md. */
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
        /* Heap streams always close. Exhumed also closes temporary files
         * regardless of their index in the standard stream array. */
#ifdef RELEASE_EU
        if (!(stream->flags.bytes[1] & 0x40) && !(stream->flags.bytes[1] & 8)) {
#else
        if (!(stream->flags.bytes[1] & 0x40)) {
#endif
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

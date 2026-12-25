#include "rtstream.h"

extern StreamLink *__OpenStreams;
extern int flush_stream(RuntimeStream *);
#pragma aux flush_stream "__flush_" modify exact [eax];

int __flushall(unsigned long mask);

/* Place this wrapper first so Watcom falls through to the shared body. */
int flushall(void)
{
    return __flushall(~0UL);
}

int __flushall(unsigned long mask)
{
    StreamLink *link = __OpenStreams;
    int count = 0;
    goto check_link;
    do {
        RuntimeStream *stream = link->stream;
        if (stream->flags.word & mask) {
            ++count;
            if (stream->flags.bytes[1] & 0x10)
                flush_stream(stream);
        }
        link = link->next;
check_link:
        ;
    } while (link);
    return count;
}

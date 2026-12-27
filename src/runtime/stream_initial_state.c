#include "rtstream.h"

extern StreamLink *__OpenStreams;

/* The five standard handles are stdin, stdout, stderr, AUX and PRN. */
RuntimeStream __iob[20] = {
    {0, 0, 0, {1}, 0},
    {0, 0, 0, {2}, 1},
    {0, 0, 0, {2}, 2},
    {0, 0, 0, {3}, 3},
    {0, 0, 0, {2}, 4}
};
char __tmpfnext = 'a';
unsigned _fmode = 0x100; /* text */

/* Keep the startup list provider linked with the static stream table. */
static StreamLink **force = &__OpenStreams;
StreamLink *__ClosedStreams;

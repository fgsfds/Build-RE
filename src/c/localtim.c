/* Watcom DOS calendar routines adapted from Deer-RE 15ef119.
 * See docs/C-RESTORATION-PROGRESS.md. */
#include "rttime.h"

#ifndef RELEASE_EU
/* Keep the result pointer in ESI across timezone setup. Exhumed
 * reuses the incoming EDX for the first conversion. */
#pragma aux tzset modify [edx];
#endif

struct tm *_localtime(const time_t *timer, struct tm *out)
{
    time_t seconds;

    tzset();
    seconds = *timer;
    __brktime(EPOCH_DAYS, seconds, timezone, out);
    if (__isindst(out))
        __brktime(EPOCH_DAYS, seconds, timezone - __dst_adjust, out);
    return out;
}

static struct tm The_time;

struct tm *localtime(const time_t *timer)
{
    return _localtime(timer, &The_time);
}

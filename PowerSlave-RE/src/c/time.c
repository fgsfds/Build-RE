/* Adapted from Deer-RE's DOS runtime at 1a00edd.
 * See docs/C-RESTORATION-PROGRESS.md for the release differences. */
#include "rttime.h"

#ifdef RELEASE_EU
#define in_ebx(t) (t)
#else
extern time_t in_ebx(time_t);
#pragma aux in_ebx = parm [ebx] value [ebx] modify exact [];
#endif

time_t time(time_t *out)
{
    struct tm now;
    time_t seconds;
    /* Round fractions of a second before normalizing the calendar. */
    if (__getctime(&now) >= 500)
        ++now.tm_sec;
    seconds = in_ebx(mktime(&now));
    if (out)
        *out = seconds;
    return seconds;
}

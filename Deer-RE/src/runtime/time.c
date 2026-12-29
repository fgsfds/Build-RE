#include "rttime.h"

time_t time(time_t *out)
{
    struct tm now;
    time_t seconds;
    /* Round fractions of a second before normalizing the calendar. */
    if (__getctime(&now) >= 500)
        ++now.tm_sec;
    seconds = mktime(&now);
    if (out)
        *out = seconds;
    return seconds;
}

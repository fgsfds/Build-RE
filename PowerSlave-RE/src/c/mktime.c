/* Adapted from Deer-RE's DOS runtime at 1a00edd.
 * See docs/C-RESTORATION-PROGRESS.md for the release differences. */
#include "rttime.h"

/* The modulo divisor and the base year reuse ESI. The normalized month
 * survives the leap-year check in EDI. Both constraints emit no code. */
extern int in_esi(int);
#pragma aux in_esi = parm [esi] value [esi] modify exact [];
extern int in_edi(int);
#pragma aux in_edi = parm [edi] value [edi] modify exact [];

time_t mktime(struct tm *date)
{
    int month, year;
    long days, seconds;
    const short *starts = __diyr.days;

    month = date->tm_mon % in_esi(12);
    year = in_esi(date->tm_year);
    /* Check the original lower bound before folding in the extra months. */
    if (year < -184844639L)
        return (time_t)-1;
    year += date->tm_mon / 12;
    while (month < 0) {
        --year;
        month += 12;
    }
    if (year < 0)
        return (time_t)-1;
    if (__leapyear(year + 1900))
        starts = __dilyr.days;
    /* January 1900 is the calendar origin. That century had no leap day. */
    days = year * 365L + ((year + 3) >> 2) + starts[in_edi(month)] + date->tm_mday;
    --days;
    if (year != 0)
        --days;
    seconds = (date->tm_hour * 60L + date->tm_min) * 60L + date->tm_sec;
    while (seconds < 0) {
        --days;
        seconds += DAY_SECONDS;
    }

    __brktime(days, seconds, 0L, date);
    tzset();
    seconds += timezone;
    if (date->tm_isdst < 0)
        __isindst(date);
    if (date->tm_isdst > 0)
        seconds -= __dst_adjust;
    while (seconds < 0) {
        --days;
        seconds += DAY_SECONDS;
    }
    /* An offset can still carry December 31, 1969 into the first UTC day. */
    if (days < EPOCH_DAYS - 1)
        return (time_t)-1;
    if (days == EPOCH_DAYS - 1) {
        seconds -= DAY_SECONDS;
        if (timezone <= 0 || seconds < 0)
            return (time_t)-1;
    } else {
        seconds += (days - EPOCH_DAYS) * DAY_SECONDS;
    }
    return seconds;
}

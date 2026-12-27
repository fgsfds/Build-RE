/* Watcom DOS calendar routines adapted from Deer-RE 15ef119.
 * See docs/C-RESTORATION-PROGRESS.md. */
#include "rttime.h"

struct tm *__brktime(unsigned long days, time_t seconds, long offset, struct tm *out)
{
    unsigned year, day, month, length;
    unsigned rest;
#ifndef RELEASE_EU
    unsigned calendar;
#endif
    const short *starts;

    /* Borrow one day before subtracting a positive local offset. */
    if (seconds < DAY_SECONDS / 2 && offset > 0) {
        seconds += DAY_SECONDS;
        seconds -= offset;
        days += seconds / DAY_SECONDS;
        --days;
    } else {
        seconds -= offset;
        days += seconds / DAY_SECONDS;
    }
    rest = seconds % DAY_SECONDS;
    out->tm_hour = rest / 3600;
    rest %= 3600;
    out->tm_min = rest / 60;
    out->tm_sec = rest % 60;

    /* Bound the year from below, then consume the residual days. */
    year = days / 366;
    day = days - year * 365;
    if (year > 0)
        day -= (year - 1) / 4;
    length = 365 + __leapyear(year + 1900);
    while (day >= length) {
        day -= length;
        ++year;
    }
#ifdef RELEASE_EU
    out->tm_year = year;
    out->tm_yday = day;
    starts = __diyr.days;
    if (__leapyear(year + 1900))
#else
    /* Preserve the DOS store order across the leap-year calculation. */
    starts = __diyr.days;
    ((volatile struct tm *)out)->tm_yday = day;
    calendar = year + 1900;
    out->tm_year = year;
    if (__leapyear(calendar))
#endif
        starts = __dilyr.days;
    month = day / 31;
    if (day >= starts[month + 1])
        ++month;
    out->tm_mon = month;
    out->tm_mday = day - starts[month] + 1;
    out->tm_wday = (days + 1) % 7;
    return out;
}

#ifndef RELEASE_EU
/* Keep the output pointer in the fourth argument register. */
extern struct tm *utc_result(struct tm *);
#pragma aux utc_result = "" parm nomemory [ecx] value [ecx] modify exact [];
#endif

struct tm *_gmtime(const time_t *timer, struct tm *out)
{
    out->tm_isdst = 0;
#ifdef RELEASE_EU
    return __brktime(EPOCH_DAYS, *timer, 0L, out);
#else
    return __brktime(EPOCH_DAYS, *timer, 0L, utc_result(out));
#endif
}

static struct tm The_time;

struct tm *gmtime(const time_t *timer)
{
    return _gmtime(timer, &The_time);
}

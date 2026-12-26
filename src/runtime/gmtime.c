#include "rttime.h"

struct tm *__brktime(unsigned long days, time_t seconds, long offset, struct tm *out)
{
    unsigned year, day, month, length;
    unsigned rest;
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
    out->tm_year = year;
    out->tm_yday = day;
    starts = __diyr.days;
    if (__leapyear(year + 1900))
        starts = __dilyr.days;
    month = day / 31;
    if (day >= starts[month + 1])
        ++month;
    out->tm_mon = month;
    out->tm_mday = day - starts[month] + 1;
    out->tm_wday = (days + 1) % 7;
    return out;
}

struct tm *_gmtime(const time_t *timer, struct tm *out)
{
    out->tm_isdst = 0;
    return __brktime(EPOCH_DAYS, *timer, 0L, out);
}

static struct tm The_time;

struct tm *gmtime(const time_t *timer)
{
    return _gmtime(timer, &The_time);
}

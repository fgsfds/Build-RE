/* Deterministic time zone and rule fixtures. The DOS library supplies
 * mktime for the weekday calculation. No host clock or TZ is needed. */
#include "rttime.h"

extern int puts(const char *);
extern int strcmp(const char *, const char *);
extern char *asctime(const struct tm *);
extern char *ctime(const time_t *);
extern char *_ctime(const time_t *, char *);

long timezone, __dst_adjust = 3600;
int daylight = 1;
char *tzname[2] = { "STD", "" };
struct tm __start_dst = { 0, 0, 2, 1, 3, 0, 0, 0, 0 };
struct tm __end_dst = { 0, 0, 2, 5, 9, 0, 0, 0, 0 };

void tzset(void) { }

static int local_hour(time_t stamp, int hour, int active)
{
    struct tm local;
    return _localtime(&stamp, &local) == &local &&
           local.tm_hour == hour && local.tm_isdst == active;
}

int main(void)
{
    time_t epoch = 0;
    time_t leap_day = 825597296UL;
    time_t april = 828842400UL, october = 846381600UL;
    struct tm *utc, *local;
    struct tm swap;
    char buffer[26];

    if (__leapyear(1900) || !__leapyear(1996) || !__leapyear(2000) || __leapyear(2100))
        return 1;
    utc = gmtime(&leap_day);
    if (utc->tm_yday != 59 || utc->tm_wday != 4 || utc->tm_isdst ||
        strcmp(asctime(utc), "Thu Feb 29 12:34:56 1996\n"))
        return 2;

    timezone = 3600;
    local = localtime(&epoch);
    if (local == utc || local->tm_year != 69 || local->tm_yday != 364 ||
        local->tm_hour != 23 || local->tm_isdst || utc->tm_mday != 29)
        return 3;
    if (strcmp(ctime(&epoch), "Wed Dec 31 23:00:00 1969\n") ||
        _ctime(&epoch, buffer) != buffer || strcmp(buffer, ctime(&epoch)))
        return 4;

    /* Boundaries use standard time, first Sunday in April and last
     * Sunday in October. Check both seconds around each transition. */
    timezone = 0;
    tzname[1] = "DST";
    if (!local_hour(april - 1, 1, 0) || !local_hour(april, 3, 1))
        return 5;
    if (!local_hour(october - 1, 2, 1) || !local_hour(october, 2, 0))
        return 6;

    swap = __start_dst;
    __start_dst = __end_dst;
    __end_dst = swap;
    if (!local_hour(820497600UL, 13, 1) || !local_hour(836222400UL, 12, 0))
        return 7;
    puts("Calendar, clock and daylight rules passed");
    return 0;
}

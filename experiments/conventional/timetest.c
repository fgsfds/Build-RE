/* Fixed TZ strings and calendar cases for both DOS runtime profiles. */
#include "rttime.h"

extern int puts(const char *);
extern int strcmp(const char *, const char *);
extern char *asctime(const struct tm *);
extern char *ctime(const time_t *);
extern char *_ctime(const time_t *, char *);

static char *environment;

char *getenv(const char *name)
{
    return name[0] == 'T' && name[1] == 'Z' && name[2] == 0 ? environment : 0;
}

static int calendar_state(void);

static int local_hour(time_t stamp, int hour, int active)
{
    struct tm local;
    return _localtime(&stamp, &local) == &local &&
           local.tm_hour == hour && local.tm_isdst == active;
}

static int check_cases(void)
{
    time_t epoch = 0;
    time_t leap_day = 825597296UL;
    time_t april = 828842400UL, october = 846381600UL;
    struct tm *utc, *local;
    struct tm swap;
    char buffer[26];
    time_t result, observed;
    int error;
#ifdef RELEASE_EU
    struct tm now;
    int millis;
#endif

    tzset();
    /* Exercise time() with the emulator's DOS clock. No particular date
     * is required, only agreement between the return and output values. */
    observed = (time_t)-1;
    result = time(&observed);
    if (result == (time_t)-1 || result != observed)
        return 14;
#ifdef RELEASE_EU
    millis = __getctime(&now);
    if (millis < 0 || millis > 990 || millis % 10 || now.tm_isdst != -1)
        return 16;
    if (mktime(&now) == (time_t)-1)
        return 17;
#endif
    error = calendar_state();

    if (error)
        return error;

    if (__leapyear(1900) || !__leapyear(1996) || !__leapyear(2000) || __leapyear(2100))
        return 1;
    utc = gmtime(&leap_day);
    if (utc->tm_yday != 59 || utc->tm_wday != 4 || utc->tm_isdst ||
        strcmp(asctime(utc), "Thu Feb 29 12:34:56 1996\n"))
        return 2;

    __parse_tz("STD1");
    local = localtime(&epoch);
    if (local == utc || local->tm_year != 69 || local->tm_yday != 364 ||
        local->tm_hour != 23 || local->tm_isdst || utc->tm_mday != 29)
        return 3;
    if (strcmp(ctime(&epoch), "Wed Dec 31 23:00:00 1969\n") ||
        _ctime(&epoch, buffer) != buffer || strcmp(buffer, ctime(&epoch)))
        return 4;

    /* Boundaries use standard time, first Sunday in April and last
     * Sunday in October. Check both seconds around each transition. */
#ifdef RELEASE_EU
    /* This parser subtracts the daylight advance from the end rule. */
    __parse_tz("STD0DST,M4.1.0/2,M10.5.0/3");
#else
    __parse_tz("STD0DST,M4.1.0/2,M10.5.0/2");
#endif
    if (__end_dst.tm_hour != 2 || __end_dst.tm_mday != 5)
        return 15;
    if (!local_hour(april - 1, 1, 0) || !local_hour(april, 3, 1))
        return 5;
    if (!local_hour(october - 1, 2, 1) || !local_hour(october, 2, 0))
        return 6;

    swap = __start_dst;
    __start_dst = __end_dst;
    __end_dst = swap;
    if (!local_hour(820497600UL, 13, 1) || !local_hour(836222400UL, 12, 0))
        return 7;
    return 0;
}

static int calendar_state(void)
{
    struct tm date = {60, 59, 23, 31, 0, 70, 0, 0, 0};

    if (strcmp(tzname[0], "EST") || strcmp(tzname[1], "EDT") ||
        timezone != 18000 || __dst_adjust != 3600 || daylight != 1)
        return 8;
#ifdef RELEASE_EU
    if (__end_dst.tm_hour != 1)
        return 9;
#else
    if (__end_dst.tm_hour != 2)
        return 9;
#endif
    environment = ":EAST-5:30:15";
    tzset();
    if (strcmp(tzname[0], "EAST") || timezone != -19815L || daylight || tzname[1][0])
        return 10;
    environment = "ABC+2DEF+1,J60/1:02:03,310/3";
    tzset();
    if (strcmp(tzname[0], "ABC") || strcmp(tzname[1], "DEF") ||
        !daylight || timezone != 7200 || __dst_adjust != 3600 ||
        __start_dst.tm_isdst != 1 || __start_dst.tm_yday != 60 ||
        __start_dst.tm_hour != 1 || __start_dst.tm_min != 2 || __start_dst.tm_sec != 3 ||
        __end_dst.tm_isdst != -1 || __end_dst.tm_yday != 310)
        return 11;
    environment = 0;
    __parse_tz("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdef0");
    if (strcmp(tzname[0], "ABCDEFGHIJKLMNOPQRSTUVWXYZabcd") || timezone || daylight)
        return 12;
    if (mktime(&date) != 2678400UL || date.tm_year != 70 || date.tm_mon != 1 ||
        date.tm_mday != 1 || date.tm_hour || date.tm_min || date.tm_sec || date.tm_wday != 0)
        return 13;

    /* The previous day is accepted only with a positive zone offset.
     * At UTC the broken-down result rolls over but the call fails. */
    date.tm_sec = 60;
    date.tm_min = 59;
    date.tm_hour = 23;
    date.tm_mday = 31;
    date.tm_mon = 11;
    date.tm_year = 69;
    date.tm_isdst = 0;
    if (mktime(&date) != (time_t)-1 || date.tm_year != 70 || date.tm_mon != 0 ||
        date.tm_mday != 1 || date.tm_wday != 4)
        return 18;
    return 0;
}

int main(void)
{
    int result = check_cases();
    if (result) {
        char message[] = "Failed calendar case 00";
        message[sizeof(message) - 3] += result / 10;
        message[sizeof(message) - 2] += result % 10;
        puts(message);
    } else {
        puts("Calendar, clock and daylight rules passed");
    }
    return result;
}

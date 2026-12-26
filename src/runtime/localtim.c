typedef unsigned long time_t;

struct tm {
    int tm_sec, tm_min, tm_hour;
    int tm_mday, tm_mon, tm_year;
    int tm_wday, tm_yday, tm_isdst;
};

/* Days from 1900-01-01 to 1970-01-01. */
#define EPOCH_DAYS 25567L

extern long timezone, __dst_adjust;
extern void tzset(void);
extern void __brktime(long, time_t, long, struct tm *);
extern int __isindst(struct tm *);
#pragma aux tzset modify exact [eax];
#pragma aux __brktime modify exact [eax edx ebx ecx];
#pragma aux __isindst modify exact [eax];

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

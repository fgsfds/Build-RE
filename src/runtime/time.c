struct tm {
    int tm_sec, tm_min, tm_hour, tm_mday, tm_mon, tm_year, tm_wday, tm_yday, tm_isdst;
};
extern int __getctime(struct tm *);
extern unsigned long mktime(struct tm *);

unsigned long time(unsigned long *out)
{
    struct tm now;
    unsigned long seconds;
    /* Round fractions of a second before normalizing the calendar. */
    if (__getctime(&now) >= 500)
        ++now.tm_sec;
    seconds = mktime(&now);
    if (out)
        *out = seconds;
    return seconds;
}

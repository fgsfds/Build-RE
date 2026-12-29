#include "rttime.h"

extern void *memcpy(void *, const void *, unsigned);
#pragma intrinsic(memcpy);
extern char *getenv(const char *);
extern void __parse_tz(const char *);
#pragma aux getenv modify exact [eax];
#pragma aux __parse_tz modify exact [eax];

struct tm __start_dst = {0, 0, 2, 1, 3, 0, 0, 0, 0};
struct tm __end_dst = {0, 0, 1, 5, 9, 0, 0, 0, 0};
long timezone = 5 * 3600L;
long __dst_adjust = 3600L;
int daylight = 1;
static char stzone[31] = "EST";
static char dtzone[31] = "EDT";
char *tzname[2] = {stzone, dtzone};

static union {
    struct { unsigned cache : 1, valid : 1; } flags;
    unsigned char low;
    unsigned word;
} tzFlag = {{1, 0}};

/* SETNE supplies DL. Only bit zero of the enclosing register is used.
 * These register constraints emit no instructions. */
extern unsigned flag_bit(unsigned char);
#pragma aux flag_bit = parm nomemory [dl] value [edx] modify exact [];
extern int enable_in_edx(int);
#pragma aux enable_in_edx = parm [edx] value [edx] modify exact [edx];
extern unsigned char flags_ch(unsigned char);
#pragma aux flags_ch = parm [ch] value [ch] modify exact [];

int __CacheOSTZ(int enable)
{
    unsigned state;
    unsigned char bits;
    int old = tzFlag.flags.cache;

    /* The DOS member toggles the cache bit, then uses enable for the
     * valid bit. It clears that bit by byte and sets it by dword. */
    tzFlag.flags.cache = ~old;
    state = flag_bit(enable_in_edx(enable) != 0);
    bits = tzFlag.low;
    state = enable_in_edx(state & 1);
    bits &= ~2;
    tzFlag.low = flags_ch(bits);
    tzFlag.word |= state << 1;
    return old;
}

static void tryOSTimeZone(void)
{
    if (tzFlag.flags.cache && tzFlag.flags.valid)
        return;
    tzFlag.flags.valid = 1;
}

void tzset(void)
{
    char *tz = getenv("TZ");

    if (tz)
        __parse_tz(tz);
    else
        tryOSTimeZone();
}

static const char *parse_time(const char *p, int *result)
{
    int number = 0;

    while ((int)*p >= '0' && (int)*p <= '9') {
        number = number * 10 + *p - '0';
        ++p;
    }
    *result = number;
    return p;
}

static const char *parse_offset(const char *p, char *zone, long *offset)
{
    const char *first;
    char ch;
    int negative;
    int hour, minute, second;
    int length;

    if ((int)*p == ':')
        ++p;
    first = p;
    while ((ch = *p) && (int)ch != ',' && (int)ch != '-' && (int)ch != '+' &&
           ((int)ch < '0' || (int)ch > '9'))
        ++p;
    length = p - first;
    if (length > 30)
        length = 30;
    memcpy(zone, first, length);
    zone[length] = '\0';
    negative = 0;
    if ((int)ch == '-') {
        negative = 1;
        ++p;
    } else if ((int)ch == '+') {
        ++p;
    }
    ch = *p;
    if ((int)ch >= '0' && (int)ch <= '9') {
        hour = minute = second = 0;
        p = parse_time(p, &hour);
        if ((int)*p == ':') {
            p = parse_time(p + 1, &minute);
            if ((int)*p == ':')
                p = parse_time(p + 1, &second);
        }
        *offset = (hour * 60L + minute) * 60L + second;
        if (negative)
            *offset = -*offset;
    }
    return p;
}

static const char *parse_rule(const char *p, struct tm *rule)
{
    int kind, n;
    int hour, minute, second;

    /* tm_isdst distinguishes a zero-based day, a J day that skips
     * February 29, and a month.week.weekday rule. */
    kind = -1;
    if ((int)*p == 'J') {
        kind = 1;
        ++p;
    }
    if ((int)*p == 'M') {
        kind = 0;
        ++p;
    }
    rule->tm_isdst = kind;
    p = parse_time(p, &n);
    if (kind != 0) {
        rule->tm_yday = n;
    } else {
        rule->tm_mon = n - 1;
        if ((int)*p == '.') {
            p = parse_time(p + 1, &n);
            rule->tm_mday = n;
            if ((int)*p == '.') {
                p = parse_time(p + 1, &n);
                rule->tm_wday = n;
            }
        }
        rule->tm_yday = 0;
    }
    hour = 2;
    minute = second = 0;
    if ((int)*p == '/') {
        p = parse_time(p + 1, &hour);
        if ((int)*p == ':') {
            p = parse_time(p + 1, &minute);
            if ((int)*p == ':')
                p = parse_time(p + 1, &second);
        }
    }
    rule->tm_sec = second;
    rule->tm_min = minute;
    rule->tm_hour = hour;
    return p;
}

void __parse_tz(const char *p)
{
    long offset;

    daylight = 0;
    p = parse_offset(p, stzone, &timezone);
    if (*p == '\0') {
        dtzone[0] = '\0';
        return;
    }
    daylight = 1;
    offset = timezone - 3600L;
    p = parse_offset(p, dtzone, &offset);
    __dst_adjust = timezone - offset;
    if ((int)*p == ',')
        p = parse_rule(p + 1, &__start_dst);
    if ((int)*p == ',') {
        parse_rule(p + 1, &__end_dst);
        /* Store the end transition in standard time. */
        __end_dst.tm_hour -= __dst_adjust / 3600L;
        __end_dst.tm_min -= (__dst_adjust / 60L) % 60L;
        __end_dst.tm_sec -= __dst_adjust % 60L;
    }
}

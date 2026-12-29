/* Adapted from Deer-RE's DOS runtime at 1a00edd.
 * See docs/C-RESTORATION-PROGRESS.md for the release differences. */
#include "rttime.h"

extern void *memcpy(void *, const void *, unsigned);
#pragma intrinsic(memcpy);
extern char *getenv(const char *);
#ifdef RELEASE_EU
#pragma aux getenv modify exact [eax];
#endif
#pragma aux __parse_tz modify exact [eax];

/* The PowerSlave runtimes compare bytes directly. Exhumed widens
 * them to int and maintains a separate operating system cache. */
#ifdef RELEASE_EU
#define TEST_BYTE(c) ((int)(c))
#define in_eax(n) (n)
#define in_edi(p) (p)
#define in_edx(p) (p)
#define in_ecx(n) (n)
#define in_esi(n) (n)
#define in_eax_addr(p) (p)
#define END_HOUR 1
#else
#define TEST_BYTE(c) (c)
#define END_HOUR 2

/* Register constraints for the length, copy destination, terminating
 * byte, sign and parse cursor. None emit instructions. */
extern int in_ecx(int);
#pragma aux in_ecx = parm [ecx] value [ecx] modify exact [];

extern char *in_eax_addr(char *);
#pragma aux in_eax_addr = parm [eax] value [eax] modify exact [];

extern int in_esi(int);
#pragma aux in_esi = parm [esi] value [esi] modify exact [];

extern char *in_edi(char *);
#pragma aux in_edi = parm [edi] value [edi] modify exact [];

extern const char *in_edx(const char *);
#pragma aux in_edx = parm [edx] value [edx] modify exact [];

extern int in_eax(int);
#pragma aux in_eax = parm [eax] value [eax] modify exact [];
#endif

struct tm __start_dst = {0, 0, 2, 1, 3, 0, 0, 0, 0};
struct tm __end_dst = {0, 0, END_HOUR, 5, 9, 0, 0, 0, 0};
long timezone = 5 * 3600L;
long __dst_adjust = 3600L;
int daylight = 1;
static char stzone[31] = "EST";
static char dtzone[31] = "EDT";
char *tzname[2] = {stzone, dtzone};

#ifdef RELEASE_EU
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

#else
void tryOSTimeZone(void)
{
    /* Both PowerSlave builds export this single RET. */
}
#endif

void tzset(void)
{
    char *tz = getenv("TZ");

#ifdef RELEASE_EU
    if (tz)
        __parse_tz(tz);
    else
        tryOSTimeZone();
#else
    if (!tz)
        tryOSTimeZone();
    else
        __parse_tz(tz);
#endif
}

static const char *parse_time(const char *p, int *result)
{
    int number = 0;

    while (TEST_BYTE(*p) >= '0' && TEST_BYTE(*p) <= '9') {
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

    if (TEST_BYTE(*p) == ':')
        ++p;
    first = p;
    while ((ch = *p) && TEST_BYTE(ch) != ',' && TEST_BYTE(ch) != '-' && TEST_BYTE(ch) != '+' &&
           (TEST_BYTE(ch) < '0' || TEST_BYTE(ch) > '9'))
        ++p;
    length = in_eax(p - first);
    if (length > 30)
        length = 30;
    memcpy(in_edi(zone), first, length);
    *in_eax_addr(zone + in_ecx(length)) = '\0';
    negative = in_esi(0);
    if (TEST_BYTE(ch) == '-') {
        negative = 1;
        ++p;
    } else if (TEST_BYTE(ch) == '+') {
        ++p;
    }
    ch = *p;
    if (TEST_BYTE(ch) >= '0' && TEST_BYTE(ch) <= '9') {
        hour = minute = second = 0;
        p = in_edx(parse_time(p, &hour));
        if (TEST_BYTE(*p) == ':') {
            p = in_edx(parse_time(p + 1, &minute));
            if (TEST_BYTE(*p) == ':')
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
    if (TEST_BYTE(*p) == 'J') {
        kind = 1;
        ++p;
    }
    if (TEST_BYTE(*p) == 'M') {
        kind = 0;
        ++p;
    }
    rule->tm_isdst = kind;
    p = parse_time(p, &n);
    if (kind != 0) {
        rule->tm_yday = n;
    } else {
        rule->tm_mon = n - 1;
        if (TEST_BYTE(*p) == '.') {
            p = parse_time(p + 1, &n);
            rule->tm_mday = n;
            if (TEST_BYTE(*p) == '.') {
                p = parse_time(p + 1, &n);
                rule->tm_wday = n;
            }
        }
        rule->tm_yday = 0;
    }
    hour = 2;
    minute = second = 0;
    if (TEST_BYTE(*p) == '/') {
        p = in_edx(parse_time(p + 1, &hour));
        if (TEST_BYTE(*p) == ':') {
            p = in_edx(parse_time(p + 1, &minute));
            if (TEST_BYTE(*p) == ':')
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
    p = parse_offset(in_edx(p), dtzone, &offset);
    __dst_adjust = timezone - offset;
    if (TEST_BYTE(*p) == ',')
        p = parse_rule(p + 1, &__start_dst);
    if (TEST_BYTE(*p) == ',') {
#ifdef RELEASE_EU
        parse_rule(p + 1, &__end_dst);
        /* Store the end transition in standard time. */
        __end_dst.tm_hour -= __dst_adjust / 3600L;
        __end_dst.tm_min -= (__dst_adjust / 60L) % 60L;
        __end_dst.tm_sec -= __dst_adjust % 60L;
#else
        ++p;
        parse_rule(p, &__end_dst);
#endif
    }
}

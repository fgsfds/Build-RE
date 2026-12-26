#ifndef RDH_RTTIME_H
#define RDH_RTTIME_H

typedef unsigned long time_t;

struct tm {
    int tm_sec, tm_min, tm_hour;
    int tm_mday, tm_mon, tm_year;
    int tm_wday, tm_yday, tm_isdst;
};

/* Days from 1900-01-01 to 1970-01-01. */
#define EPOCH_DAYS 25567L
#define DAY_SECONDS 86400L

extern long timezone, __dst_adjust;
/* The type carries const on the whole table so WCC puts it in CONST2. */
typedef struct { short days[13]; } MonthStarts;
extern const MonthStarts __diyr, __dilyr;
extern struct tm __start_dst, __end_dst;
extern char *tzname[2];
extern int __leapyear(int);
extern int __getctime(struct tm *);
extern void tzset(void);
extern struct tm *__brktime(unsigned long, time_t, long, struct tm *);
extern int __isindst(struct tm *);
extern time_t mktime(struct tm *);
extern struct tm *_localtime(const time_t *, struct tm *);
extern struct tm *localtime(const time_t *);
#pragma aux tzset modify exact [eax];
#pragma aux __brktime modify exact [eax edx ebx ecx];
#pragma aux __isindst modify exact [eax];
#pragma aux __leapyear modify exact [eax];

#endif

/* Watcom DOS calendar routines adapted from Deer-RE 15ef119.
 * See docs/C-RESTORATION-PROGRESS.md. */
#include "rttime.h"

typedef struct {
    int quot, rem;
} div_t;
extern div_t div(int, int);
#pragma intrinsic(div);

static void convDec(int n, int pos, char *out)
{
    div_t pair;

    pair = div(n, 10);
    out[pos] = pair.quot + '0';
    out[pos + 1] = pair.rem + '0';
}

#ifndef RELEASE_EU
/* The earlier runtime loads the year remainder into EAX before
 * setting the column number in EDX. No instructions in this identity. */
extern int last_digits(int);
#pragma aux last_digits = "" parm nomemory [eax] value [eax] modify exact [];
#endif

char *_asctime(const struct tm *date, char *out)
{
    /* The runtime stores the three initials in separate rows, without NULs. */
    typedef struct { char row[3][12]; } MonthNames;
    static const MonthNames months = {{"JFMAMJJASOND", "aeapauuuecoe", "nbrrynlgptvc"}};
    typedef struct { char row[3][7]; } DayNames;
    static const DayNames days = {{"SMTWTFS", "uouehra", "nneduit"}};
    int index;
    div_t year;

    index = date->tm_wday;
    out[0] = days.row[0][index];
    out[1] = days.row[1][index];
    out[2] = days.row[2][index];
    out[3] = ' ';
    index = date->tm_mon;
    out[4] = months.row[0][index];
    out[5] = months.row[1][index];
    out[6] = months.row[2][index];
    out[7] = ' ';
    convDec(date->tm_mday, 8, out);
#ifdef RELEASE_EU
    if ((int)out[8] == '0')
#else
    if (out[8] == '0')
#endif
        out[8] = ' ';
    out[10] = ' ';
    convDec(date->tm_hour, 11, out);
    out[13] = ':';
    convDec(date->tm_min, 14, out);
    out[16] = ':';
    convDec(date->tm_sec, 17, out);
    out[19] = ' ';
    year = div(date->tm_year, 100);
    convDec(year.quot + 19, 20, out);
#ifdef RELEASE_EU
    convDec(year.rem, 22, out);
#else
    convDec(last_digits(year.rem), 22, out);
#endif
    out[24] = '\n';
    out[25] = '\0';
    return out;
}

char *_ctime(const time_t *timer, char *out)
{
    struct tm local;

    return _asctime(_localtime(timer, &local), out);
}

char *asctime(const struct tm *);

char *ctime(const time_t *timer)
{
    return asctime(localtime(timer));
}

static char result[26];

char *asctime(const struct tm *date)
{
    return _asctime(date, result);
}

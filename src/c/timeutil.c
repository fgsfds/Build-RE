/* Watcom DOS calendar routines adapted from Deer-RE 15ef119.
 * See docs/C-RESTORATION-PROGRESS.md. */
#include "rttime.h"

const MonthStarts __diyr = {{0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334, 365}};
const MonthStarts __dilyr = {{0, 31, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335, 366}};

int __leapyear(int year)
{
    if ((year & 3) == 0) {
        if (year % 100 != 0)
            return 1;
        if (year % 400 == 0)
            return 1;
    }
    return 0;
}

static int calc_yday(const struct tm *rule, int year)
{
    int week, day, length, index, sum;

    /* Rule zero selects a weekday of a month. Week five denotes
     * the last occurrence even if there are only four. */
    if (rule->tm_isdst == 0) {
        struct tm first;
        if (__leapyear(year + 1900))
            length = __dilyr.days[rule->tm_mon + 1] - __dilyr.days[rule->tm_mon];
        else
            length = __diyr.days[rule->tm_mon + 1] - __diyr.days[rule->tm_mon];
        first.tm_sec = 0;
        first.tm_min = 0;
        first.tm_hour = 0;
        first.tm_mday = 1;
        first.tm_mon = rule->tm_mon;
        first.tm_year = year;
        first.tm_isdst = 0;
        mktime(&first);
        day = (rule->tm_wday - first.tm_wday + 7) % 7;
        if (rule->tm_mday == 5) {
            index = rule->tm_mday - 1;
            sum = 1 + day + 7 * index;
            if (sum > length)
                week = rule->tm_mday - 2;
            else
                week = rule->tm_mday - 1;
        } else {
            week = rule->tm_mday - 1;
        }
        return first.tm_yday + day + week * 7;
    }
    /* Julian day rules count from one. Ordinal days count from zero. */
    if (rule->tm_isdst == 1)
        return rule->tm_yday - 1;
    return rule->tm_yday;
}

#ifndef RELEASE_EU
/* Preserve the end rule in ESI while computing the start day. */
extern const struct tm *end_bound(const struct tm *);
#pragma aux end_bound = "" parm nomemory [esi] value [esi] modify exact [];
#endif

static int check_order(const struct tm *start, const struct tm *end, int year)
{
#ifdef RELEASE_EU
    if (start->tm_mon > end->tm_mon)
        return 1;
    if (start->tm_mon < end->tm_mon)
        return 0;
    if (calc_yday(start, year) > calc_yday(end, year))
        return 1;
    return 0;
#else
    int first = calc_yday(start, year);
    int reversed = 0;
    int last = calc_yday(end_bound(end), year);

    if (first > last)
        reversed = 1;
    return reversed;
#endif
}

static int time_less(const struct tm *, const struct tm *);

/* Watcom keeps the first day of the month in EAX and compares the
 * previous matching weekday in EDX for the final week. */
extern int month_start(int);
#pragma aux month_start = "" parm nomemory [eax] value [eax] modify exact nomemory [];
extern int previous_match(int);
#pragma aux previous_match = "" parm nomemory [edx] value [edx] modify exact nomemory [];

int __isindst(struct tm *date)
{
    const struct tm *end, *start;
    int active, month, reversed, check_time, at_end;
    int length, previous, today, yesterday, current, day;

    active = 0;
    if (tzname[1][0] == 0)
        return date->tm_isdst = 0;

    /* Use chronological order for the two boundaries. A season
     * spanning New Year needs the inverse of this interval. */
    reversed = check_order(&__start_dst, &__end_dst, date->tm_year);
    if (reversed) {
        start = &__end_dst;
        end = &__start_dst;
    } else {
        start = &__start_dst;
        end = &__end_dst;
    }
    month = date->tm_mon;
    if (__leapyear(date->tm_year + 1900))
        length = __dilyr.days[month + 1] - month_start(__dilyr.days[month]);
    else
        length = __diyr.days[month + 1] - month_start(__diyr.days[month]);

    check_time = 0;
    if (start->tm_isdst == 0) {
        if (month > start->tm_mon) {
            active = 1;
        } else if (month == start->tm_mon) {
            /* Find the last matching weekday as of today and yesterday. */
            current = date->tm_mday - (date->tm_wday + 7 - start->tm_wday) % 7;
            previous = date->tm_mday - 1 - (date->tm_wday + 6 - start->tm_wday) % 7;
            if (start->tm_mday == 5) {
                if (current > length - 7) {
                    active = 1;
                    if (previous <= length - 7)
                        check_time = 1;
                }
            } else {
                if (current >= 7 * (start->tm_mday - 1) + 1) {
                    active = 1;
                    if (previous < 7 * (start->tm_mday - 1) + 1)
                        check_time = 1;
                }
            }
        }
    } else {
        day = start->tm_yday;
        if (start->tm_isdst == 1) {
            if (__leapyear(date->tm_year + 1900) && day > __diyr.days[2])
                ++day;
            --day;
        }
        if (day <= date->tm_yday) {
            active = 1;
            if (day == date->tm_yday)
                check_time = 1;
        }
    }
    if (check_time)
        active = !time_less(date, start);

    if (!active) {
        if (reversed)
            active = reversed;
        return date->tm_isdst = active;
    }

    at_end = 0;
    if (end->tm_isdst == 0) {
        if (month > end->tm_mon) {
            active = 0;
        } else if (month == end->tm_mon) {
            active = 0;
            today = date->tm_mday - (date->tm_wday + 7 - end->tm_wday) % 7;
            yesterday = date->tm_mday - 1 - (date->tm_wday + 6 - end->tm_wday) % 7;
            if (end->tm_mday == 5) {
                if (today <= length - 7)
                    active = 1;
                else if (previous_match(yesterday) <= length - 7)
                    at_end = 1;
            } else {
                if (today < 7 * (end->tm_mday - 1) + 1)
                    active = 1;
                else if (yesterday < 7 * (end->tm_mday - 1) + 1)
                    at_end = 1;
            }
        }
    } else {
        day = end->tm_yday;
        if (end->tm_isdst == 1) {
            if (__leapyear(date->tm_year + 1900) && day > __diyr.days[2])
                ++day;
            --day;
        }
        if (day <= date->tm_yday) {
            active = 0;
            if (day == date->tm_yday)
                at_end = 1;
        }
    }
    if (at_end)
        active = time_less(date, end);
    if (reversed)
        active = reversed - active;
    return date->tm_isdst = active;
}

static int time_less(const struct tm *a, const struct tm *b)
{
    int less = 0;

    if (a->tm_hour < b->tm_hour ||
        (a->tm_hour == b->tm_hour && (a->tm_min < b->tm_min ||
            (a->tm_min == b->tm_min && a->tm_sec < b->tm_sec))))
        less = 1;
    return less;
}

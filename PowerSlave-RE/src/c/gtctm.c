/* Adapted from Deer-RE's DOS runtime at 1a00edd.
 * See docs/C-RESTORATION-PROGRESS.md for the release differences. */
#include "rttime.h"

union dos_clock {
    unsigned long packed;
    struct { unsigned char day, month, year, weekday; } date;
    struct { unsigned char hundredths, second, minute, hour; } time;
};

/* A single packed return in ECX keeps both halves of each DOS reply. */
extern unsigned long dos_date(void);
#pragma aux dos_date = \
    "mov ah,2ah" "int 21h" "sub cx,1900" "mov ch,al" \
    "shl ecx,16" "mov cx,dx" value [ecx] modify exact [eax ecx edx];

extern unsigned long dos_time(void);
#pragma aux dos_time = \
    "mov ah,2ch" "int 21h" "shl ecx,16" "mov cx,dx" \
    value [ecx] modify exact [eax ecx edx];

int __getctime(struct tm *out)
{
    int millis;
    union dos_clock before, after, now;

    before.packed = dos_date();
    out->tm_year = before.date.year;
    out->tm_mon = before.date.month - 1;
    out->tm_mday = before.date.day;
    now.packed = dos_time();
    out->tm_hour = now.time.hour;
    out->tm_min = now.time.minute;
    out->tm_sec = now.time.second;
    millis = now.time.hundredths * 10;

    /* Midnight may have fallen between the two DOS calls. */
    after.packed = dos_date();
    if (after.date.day != before.date.day && out->tm_hour != 23) {
        out->tm_year = after.date.year;
        out->tm_mon = after.date.month - 1;
        out->tm_mday = after.date.day;
    }
    out->tm_isdst = -1;
    return millis;
}

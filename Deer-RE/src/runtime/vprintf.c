#include "rtstream.h"

extern int __fprtf(RuntimeStream *, const char *, void *);
#pragma aux __fprtf modify exact [eax edx ebx];

int vprintf(const char *format, void *args)
{
    return __fprtf(&__iob[1], format, args);
}

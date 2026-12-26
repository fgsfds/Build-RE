#include "rtargs.h"
#include "rtstream.h"

extern RuntimeStream __iob[];
extern int __fprtf(RuntimeStream *, const char *, void *);
#pragma aux __fprtf modify exact [eax edx ebx];

int printf(const char *format, ...)
{
    RuntimeArguments args;
    START_ARGUMENTS(args, format);
    return __fprtf(&__iob[1], format, args);
}

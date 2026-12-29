#include "rtargs.h"
#include "rtstream.h"

extern int __fprtf(RuntimeStream *, const char *, void *);
#pragma aux __fprtf modify exact [eax edx ebx];

int fprintf(RuntimeStream *stream, const char *format, ...)
{
    RuntimeArguments args;
    START_ARGUMENTS(args, format);
    return __fprtf(stream, format, args);
}

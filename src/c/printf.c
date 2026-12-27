/* Watcom DOS runtime adapted from Deer-RE 0562f2d. See docs/C-RESTORATION-PROGRESS.md. */
#include "rtargs.h"
#include "rtstream.h"

int printf(const char *format, ...)
{
    RuntimeArguments args;
    START_STREAM_ARGUMENTS(args, format);
    return __fprtf(&__iob[1], format, args);
}

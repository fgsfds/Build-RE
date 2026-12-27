/* Watcom DOS runtime adapted from Deer-RE 0562f2d. See docs/C-RESTORATION-PROGRESS.md. */
#include "rtargs.h"
#define RUNTIME_MEMORY_OUTPUT
#include "rtput.h"

int sprintf(char *buffer, const char *format, ...)
{
    int n;
    RuntimeArguments args;
    START_ARGUMENTS(args, format);
    n = __prtf(buffer, format, args, mem_putc);
    buffer[n] = 0;
    return n;
}

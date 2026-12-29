/* Watcom DOS runtime adapted from Deer-RE 0562f2d. See docs/C-RESTORATION-PROGRESS.md. */
#include <stdarg.h>
#define RUNTIME_MEMORY_OUTPUT
#include "rtput.h"

int vsprintf(char *buffer, const char *format, va_list args)
{
    int n = __prtf(buffer, format, args, mem_putc);
    buffer[n] = 0;
    return n;
}

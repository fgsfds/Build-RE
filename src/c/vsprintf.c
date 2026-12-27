/* Watcom DOS runtime adapted from Deer-RE 3ce42f6. See docs/C-RESTORATION-PROGRESS.md. */
#include <stdarg.h>
#include "rtput.h"

int vsprintf(char *buffer, const char *format, va_list args)
{
    int n = __prtf(buffer, format, args, mem_putc);
    buffer[n] = 0;
    return n;
}

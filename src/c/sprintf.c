/* Watcom DOS runtime adapted from Deer-RE 0562f2d. See docs/C-RESTORATION-PROGRESS.md. */
#include "rtargs.h"
#define RUNTIME_MEMORY_OUTPUT
#include "rtput.h"

/* The PowerSlave writer passes the cursor in EBX after loading
 * the format. Exhumed sets the callback address first. */
#ifdef RELEASE_EU
#define string_values(p) (p)
#else
extern char **string_values(char **);
#pragma aux string_values = "" parm nomemory [ebx] value [ebx] modify exact nomemory [];
#endif

int sprintf(char *buffer, const char *format, ...)
{
    int n;
    RuntimeArguments args;
    const char *pattern;
    START_ARGUMENTS(args, format);
    pattern = format;
    n = __prtf(buffer, pattern, string_values(args), mem_putc);
    buffer[n] = 0;
    return n;
}

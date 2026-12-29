#define RDH_MEMORY_OUTPUT
#include "rtput.h"

int vsprintf(char *buffer, const char *format, void *args)
{
    int n = __prtf(buffer, format, args, mem_putc);
    buffer[n] = 0;
    return n;
}

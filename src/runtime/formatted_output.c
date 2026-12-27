/* Adapted from Deer-RE 0b7e2a3. */
#include "rtput.h"

int vsprintf(char *buffer, const char *format, void *args)
{
    int count = __prtf(buffer, format, args, mem_putc);
    buffer[count] = '\0';
    return count;
}

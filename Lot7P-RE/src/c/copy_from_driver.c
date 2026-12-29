#include "spacewar.h"

void lot7p_copy_from_driver(unsigned char *buffer, unsigned count)
{
    unsigned char __far *packet = (unsigned char __far *)(unsigned char *)((unsigned)lot7p_driver_buffer_segment << 4);
    while (count--)
        *buffer++ = *packet++;
}

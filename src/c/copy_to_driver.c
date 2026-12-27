#include "spacewar.h"

void lot7p_copy_to_driver(const unsigned char *buffer, unsigned count)
{
    unsigned char __far *packet = (unsigned char __far *)(unsigned char *)((unsigned)lot7p_driver_buffer_segment << 4);
    while (count--)
        *packet++ = *buffer++;
}

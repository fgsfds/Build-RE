#include "spacewar.h"

void lot7p_mark_driver_buffer(void)
{
    unsigned char __far *packet = (unsigned char __far *)(unsigned char *)((unsigned)lot7p_driver_buffer_segment << 4);
    *packet++ = 0xff;
    *packet = 0xff;
}

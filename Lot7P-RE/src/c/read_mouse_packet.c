#include "mouse.h"

void lot7p_read_mouse_packet(struct mouse_packet __far *out)
{
    lot7p_fill_bytes(&MOUSE, 0, sizeof(MOUSE));
    MOUSE.eax = 0x5301;
    MOUSE.es = ALLOCATION_SEGMENT;
    MOUSE.edx = 0;
    lot7p_simulate_mouse_interrupt(&MOUSE);
    *out = *(struct mouse_packet *)PACKET;
}

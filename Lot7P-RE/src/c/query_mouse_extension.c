#include "mouse.h"

int lot7p_query_mouse_extension(struct extension_info __far *out)
{
    lot7p_fill_bytes(&MOUSE, 0, sizeof(MOUSE));
    MOUSE.eax = 0x53c1;
    MOUSE.es = ALLOCATION_SEGMENT;
    MOUSE.edx = 0;
    lot7p_simulate_mouse_interrupt(&MOUSE);
    *out = *(struct extension_info *)PACKET;
    return MOUSE.eax == 1 ? 1 : 0;
}

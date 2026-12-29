#include "mouse.h"

int lot7p_mouse_extension_function_c2(void)
{
    lot7p_fill_bytes(&MOUSE, 0, sizeof(MOUSE));
    MOUSE.eax = 0x53c2;
    lot7p_simulate_mouse_interrupt(&MOUSE);
    return MOUSE.eax;
}

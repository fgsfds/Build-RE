#include "mouse.h"

/* The two campaign calls supply shift inputs 10 and 30. The resulting
   bit counts are 10 and 14. */
void lot7p_set_mouse_extension_fields(int value, int bits, int shift)
{
    lot7p_fill_bytes(&MOUSE, 0, sizeof(MOUSE));
    MOUSE.eax = 0x5330;
    MOUSE.ebx = (unsigned)(bits / 5) << (8 + shift / 5);
    MOUSE.ecx = value / 40;
    lot7p_simulate_mouse_interrupt(&MOUSE);
}

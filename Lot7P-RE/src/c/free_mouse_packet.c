#include "mouse.h"

void lot7p_free_mouse_packet(int selector)
{
    REGS.x.eax = 0x101;
    REGS.x.edx = (short)selector;
    lot7p_dos_interrupt(0x31, &REGS, &REGS);
}

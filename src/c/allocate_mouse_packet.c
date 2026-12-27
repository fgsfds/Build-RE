#include "mouse.h"

/* The caller passes word[1] and word[0] of the same mouse_address.
   Read the pair through the first word after both writes. */
void __far *lot7p_allocate_mouse_packet(unsigned size, short *segment, short *selector)
{
    unsigned paragraphs = (size + 15) >> 4;
    void __far *packet;

    packet = 0;
    *segment = 0;
    *selector = 0;
    lot7p_save_segment_registers(&SEGS);
    REGS.x.eax = 0x100;
    REGS.x.ebx = paragraphs;
    lot7p_dos_interrupt(0x31, &REGS, &REGS);
    if (!REGS.x.carry) {
        *segment = REGS.x.eax;
        *selector = REGS.x.edx;
        packet = (void *)((unsigned)(((union mouse_address *)(segment - 1))->pair >> 16) << 4);
    }
    return packet;
}

#include "mouse.h"

/* Pick off the selector of the protected-mode ES:EDI buffer. */
extern unsigned short image_segment(void __far *);
#pragma aux image_segment = parm [dx eax] value [dx] modify exact []

void lot7p_simulate_mouse_interrupt(struct real_regs *image)
{
    lot7p_fill_bytes(&SEGS, 0, sizeof(SEGS));
    REGS.x.eax = 0x300;
    REGS.x.ebx = 0x33;
    REGS.x.ecx = 0;
    REGS.x.edi = (unsigned)image;
    SEGS.es = image_segment(image);
    lot7p_dos_interrupt_segments(0x31, &REGS, &REGS, &SEGS);
}

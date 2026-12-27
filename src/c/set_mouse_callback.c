#include "mouse.h"

/* The driver receives the far trampoline in ES:EDX. The trampoline
   checks the near callback before dispatching. */
extern unsigned short handler_segment(mouse_handler);
#pragma aux handler_segment = parm [dx eax] value [dx] modify exact []

void lot7p_set_mouse_callback(event_handler callback, int mask)
{
    mouse_handler handler = lot7p_mouse_callback_entry;
    lot7p_mouse_callback = callback;
    lot7p_save_segment_registers(&SEGS);
    REGS.x.eax = 12;
    REGS.x.ecx = mask;
    REGS.x.edx = (unsigned)handler;
    SEGS.es = handler_segment(handler);
    lot7p_dos_interrupt_segments(0x33, &REGS, &REGS, &SEGS);
}

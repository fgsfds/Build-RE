#include "spacewar.h"
#include "dosregs.h"

/* Watcom FP_SEG takes the far address in DX:EAX and returns DX. */
extern unsigned short packet_segment(void __far *);
#pragma aux packet_segment = parm [dx eax] value [dx] modify exact []

extern void *lot7p_fill_bytes(void *, int, unsigned);
#pragma aux lot7p_fill_bytes modify exact [eax edx ebx]
extern int lot7p_dos_interrupt_segments(int, union registers *, union registers *, struct lot7p_segments *);
#pragma aux lot7p_dos_interrupt_segments modify exact [eax edx ebx ecx]

int lot7p_call_real_mode_driver(int function, void *packet)
{
    struct real_regs real;
    union registers r;
    struct lot7p_segments segments;
    int result;

    lot7p_fill_bytes(&real, 0, sizeof(real));
    lot7p_fill_bytes(&segments, 0, sizeof(segments));
    lot7p_fill_bytes(&r, 0, sizeof(r));
    lot7p_mark_driver_buffer();
    real.es = lot7p_driver_buffer_segment;
    real.ebx = 0;
    real.eax = function;
    real.ecx = 0;

    /* Simulate the interrupt with the register image on SS. */
    r.w.ax = 0x300;
    r.h.bl = lot7p_driver_interrupt;
    r.h.bh = 0;
    r.w.cx = 0;
    segments.es = packet_segment(&real);
    r.x.edi = (unsigned)&real;
    lot7p_dos_interrupt_segments(0x31, &r, &r, &segments);

    result = real.eax & 0xffff;
    if (packet)
        lot7p_copy_from_driver(packet, DRIVER_PACKET_SIZE);
    return result;
}

#include "spacewar.h"
#include "dosregs.h"

/* Watcom FP_SEG takes the far address in DX:EAX and returns DX. */
extern unsigned short packet_segment(void __far *);
#pragma aux packet_segment = parm [dx eax] value [dx] modify exact []

extern void *lot7p_fill_bytes(void *, int, unsigned);
#pragma aux lot7p_fill_bytes modify exact [eax edx ebx]
extern int lot7p_dos_interrupt_segments(int, union registers *, union registers *, struct lot7p_segments *);
#pragma aux lot7p_dos_interrupt_segments modify exact [eax edx ebx ecx]

int lot7p_query_driver_fields(int *bh, int *bl, int *ch, int *ecx)
{
    struct real_regs real;
    union registers r;
    struct lot7p_segments segments;

    lot7p_fill_bytes(&real, 0, sizeof(real));
    lot7p_fill_bytes(&segments, 0, sizeof(segments));
    lot7p_fill_bytes(&r, 0, sizeof(r));
    real.eax = 0x24;

    /* Simulate the interrupt with the register image on SS. */
    r.w.ax = 0x300;
    r.h.bl = lot7p_driver_interrupt;
    r.h.bh = 0;
    r.w.cx = 0;
    segments.es = packet_segment(&real);
    r.x.edi = (unsigned)&real;
    lot7p_dos_interrupt_segments(0x31, &r, &r, &segments);

    if (bh)
        *bh = ((int)real.ebx >> 8) & 255;
    if (bl)
        *bl = real.ebx & 255;
    if (ch)
        *ch = ((int)real.ecx >> 8) & 255;
    if (ecx)
        *ecx = real.ecx;
    return real.edx;
}

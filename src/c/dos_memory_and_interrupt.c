// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "vectors.h"

extern struct real_regs lot7p_network_regs;
extern unsigned long lot7p_dos_buffer;
extern unsigned long lot7p_buffer_segment;
extern void *lot7p_fill_bytes(void *, int, unsigned);
#pragma aux lot7p_fill_bytes modify exact [eax edx ebx]

extern unsigned data_selector(void);
#pragma aux data_selector = 0x8c 0xda value [edx] modify exact [edx]
extern unsigned short pointer_segment(unsigned, unsigned);
#pragma aux pointer_segment = parm [edx] [eax] value [dx] modify exact [eax]
extern void restore_flat_es(void);
#pragma aux restore_flat_es = "cld" 0x8c 0xd8 "mov es,ax" modify exact [eax]

#define RM lot7p_network_regs

unsigned char *lot7p_allocate_dos_memory(long size)
{
    union registers r;

    r.x.eax = 0x100;
    r.x.ebx = (long)((unsigned long)size + 15) >> 4;
    lot7p_dos_interrupt(0x31, &r, &r);
    if (r.x.carry)
        return 0;
    return (unsigned char *)((r.x.eax & 0xffff) << 4);
}

unsigned lot7p_call_real_mode_interrupt(unsigned char number, unsigned ax, unsigned bx, unsigned cx,
                                        unsigned dx, unsigned si, unsigned di)
{
    union registers r;
    struct lot7p_segments sr;

    lot7p_fill_bytes(&RM, 0, sizeof(RM));
    lot7p_fill_bytes(&sr, 0, sizeof(sr));
    RM.eax = ax;
    RM.ebx = bx;
    /* ECX arrives in the last register argument. EDX is on the stack. */
    RM.ecx = cx;
    RM.edx = dx;
    /* Convert the flat addresses to offsets in the DOS buffer. */
    RM.esi = si - lot7p_dos_buffer;
    RM.edi = di - lot7p_dos_buffer;
    RM.ds = (unsigned short)lot7p_buffer_segment;
    RM.es = (unsigned short)lot7p_buffer_segment;
    r.w.ax = 0x300;
    r.h.bl = number;
    r.h.bh = 0;
    r.w.cx = 0;
    sr.es = pointer_segment(data_selector(), (unsigned)&RM);
    r.x.edi = (unsigned)&RM;
    lot7p_dos_interrupt_segments(0x31, &r, &r, &sr);
    restore_flat_es();
    return RM.eax;
}

/*
 * Adapted from NBlood/Redneck-Rampage-RE dpmi.c, helpers.
 * Copyright (C) 1996, 2003 - 3D Realms Entertainment
 * Copyright (C) 2017-2019 Nuke.YKT
 * Original source: 1996 - Todd Replogle.
 * Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms.
 *
 * This file is free software under the GNU General Public License,
 * version 2 or (at your option) any later version.
 * Distributed without any warranty, including MERCHANTABILITY or FITNESS
 * FOR A PARTICULAR PURPOSE. See GPL-2.0.TXT for the license.
 *
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/dpmi.c
 */
#include "DPMIMEM.H"

void dpmi_real_interrupt(char irq, struct real_request *req)
{
    union registers r;
    struct segments seg;
    debug_fill(&r, 0, sizeof(r), dpmi_source_name, 0x5c, 4);
    debug_fill(&seg, 0, sizeof(seg), dpmi_source_name, 0x5d, 4);
    r.w.ax = 0x300;
    r.h.bl = irq;
    r.h.bh = 0;
    r.w.cx = 0;
    seg.es = pointer_segment(req);
    r.x.edi = (unsigned)req;
    req->ss = (dos_stack_top >> 4) & 0xffff;
    req->sp = dos_stack_top & 15;
    int386x(0x31, &r, &r, &seg);
}

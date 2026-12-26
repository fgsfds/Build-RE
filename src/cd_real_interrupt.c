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
#include "CDROM.H"

void cd_real_interrupt(short irq, struct real_request *req)
{
    union registers r;
    struct segments seg;
    fill_bytes(&r, 0, sizeof(r));
    read_segments(&seg);
    r.x.eax = 0x300;
    r.x.ebx = irq;
    r.x.ecx = 0;
    seg.es = pointer_segment((void __far *)req);
    r.x.edi = (unsigned)req;
    req->sp = 0;
    req->flags = 0;
    req->ss = req->sp;
    int386x(0x31, &r, &r, &seg);
}

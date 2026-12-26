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

unsigned dpmi_unlock_region(unsigned a, unsigned b)
{
    union registers r;
    unsigned s;
    s = a;
    total_bytes -= b;
    debug_fill(&r, 0, sizeof(r), dpmi_source_name, 0x7a, 4);
    r.w.ax = 0x601;
    r.w.bx = s >> 16;
    r.w.cx = s;
    r.w.si = b >> 16;
    r.w.di = b;
    int386(0x31, &r, &r);
    return !r.x.cflag;
}

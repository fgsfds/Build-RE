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

unsigned dpmi_find_dos_memory(void)
{
    union registers r;
    debug_fill(&r, 0, sizeof(r), dpmi_source_name, 0x27, 4);
    r.x.eax = 0x100;
    r.x.ebx = 0xffff;
    int386(0x31, &r, &r);
    if (r.x.cflag)
        return (r.x.ebx & 0xffff) << 4;
    return 0xa0000;
}

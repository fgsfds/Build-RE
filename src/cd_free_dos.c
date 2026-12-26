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

void cd_free_dos(void)
{
    union registers r;
    fill_bytes(&r, 0, sizeof(r));
    r.x.eax = 0x101;
    r.x.edx = cd_dos_selector;
    int386(0x31, &r, &r);
    if (!r.x.cflag) {
        cd_dos_segment = 0;
        cd_dos_offset = 0;
        cd_dos_selector = 0;
    }
}

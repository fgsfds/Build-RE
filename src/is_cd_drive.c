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

int is_cd_drive(unsigned short drive)
{
    void __far *buffer = cd_allocate_dos(2048);
    if (buffer) {
        fill_bytes(&cd_request, 0, sizeof(cd_request));
        cd_request.ecx = drive;
        cd_request.es = cd_dos_segment;
        cd_request.eax = 0x1505;
        cd_request.ebx = cd_dos_offset;
        cd_request.edx = 0;
        cd_real_interrupt(0x2f, &cd_request);
        cd_free_dos();
        if (cd_request.flags != 0 && (cd_request.eax == 15 || cd_request.eax == 21))
            return 0;
    }
    return 1;
}

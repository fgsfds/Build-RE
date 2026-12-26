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

int detect_cdrom(void)
{
    cd_available = 0;
    fill_bytes(&cd_request, 0, sizeof(cd_request));
    cd_request.eax = 0x1500;
    cd_request.ebx = 0;
    cd_real_interrupt(0x2f, &cd_request);
    if (cd_request.eax != 0) {
        fill_bytes(&cd_request, 0, sizeof(cd_request));
        cd_request.eax = 0x150c;
        cd_real_interrupt(0x2f, &cd_request);
        if (((unsigned char)(cd_request.ebx >> 8)) >= 2) {
            cd_available = 1;
            return 1;
        }
    }
    return 0;
}

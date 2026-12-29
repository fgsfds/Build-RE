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

int find_cd_file(const char *path)
{
    int i, old = 0, total = 0, found = 0, handle;
    _dos_getdrive(&old);
    for (i = 0; i < 26; i++)
        if (cd_drives[i] != 0 && is_cd_drive((unsigned short)i)) {
            _dos_setdrive(i + 1, &total);
            handle = open(path, 0);
            if (handle >= 0) {
                close(handle);
                found = 1;
            }
        }
    _dos_setdrive(old, &total);
    return found;
}

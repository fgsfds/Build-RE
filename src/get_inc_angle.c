/*
 * Adapted from NBlood/Redneck-Rampage-RE gamedef1.c, wrapped angle differences.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/gamedef1.c
 */
#include "HUNTABS.H"

short get_inc_angle(short a, short na)
{
    a &= 2047;
    na &= 2047;
    if (klabs(a - na) < 1024)
        return na - a;
    if (na > 1024)
        na -= 2048;
    if (a > 1024)
        a -= 2048;
    na -= 2048;
    a -= 2048;
    return na - a;
}

const unsigned char get_inc_angle_padding = 0x90;

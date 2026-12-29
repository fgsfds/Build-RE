/*
 * Adapted from NBlood/Redneck-Rampage-RE sector1.c / player1.c / menus3.c, sector and view helpers.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/tree/main
 */
#include "WEAPONS.H"
#include "USERDEFS.H"

#define RESPAWN 9
#define TRANSPORTERSTAR 1398
#define RRTILE7424 7424

extern short headspritestat[1025], nextspritestat[4096];
short badguypic(short);
#pragma aux badguypic modify exact [eax]
short spawn(short,short);
#pragma aux spawn modify exact [eax edx]
int change_sprite_stat(short,short);
#pragma aux change_sprite_stat modify exact [eax edx]

void operate_respawns(short low)
{
    short i, j, nexti;

    i = headspritestat[11];
    while (i >= 0) {
        nexti = nextspritestat[i];
        if (sprites[i].lotag == low)
            switch (sprites[i].picnum) {
                case RESPAWN:
                    if (badguypic(sprites[i].hitag) && ud.monsters_off)
                        break;

                    j = spawn(i, TRANSPORTERSTAR);
                    sprites[j].z -= (32 << 8);

                    sprites[i].extra = 54;
                    break;
                case RRTILE7424:
                    if (!ud.monsters_off)
                        change_sprite_stat(i, 119);
                    break;
            }
        i = nexti;
    }
}

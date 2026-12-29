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
#include "MOTION.H"

extern short screenpeek, camsprite;
long sprite_distance_3d(struct sprite_record *,struct sprite_record *);
#pragma aux sprite_distance_3d modify exact [eax edx]
void draw_mirror(short,short);
#pragma aux draw_mirror modify exact [eax]

void animate_camera_sprite(void)
{
    short i;

    if (camsprite <= 0)
        return;

    i = camsprite;

    if (hittype[i].temp_data[0] >= 11) {
        hittype[i].temp_data[0] = 0;

        if (players[screenpeek].newowner >= 0)
            sprites[i].owner = players[screenpeek].newowner;

        else if (sprites[i].owner >= 0 &&
                 sprite_distance_3d(&sprites[players[screenpeek].i], &sprites[i]) < 2048)
            draw_mirror(sprites[i].owner, sprites[i].picnum);
    } else
        hittype[i].temp_data[0]++;
}

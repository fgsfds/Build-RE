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
#include "USERDEFS.H"
#include "MOTION.H"


long klabs(long);
#pragma aux klabs = "test eax,eax" "jns abs_done" "neg eax" "abs_done:" parm nomemory [eax] value [eax] modify exact [eax];

short find_player_distance(struct sprite_record *s, long *d)
{
    short j, closest_player;
    long x, closest;

    /* The local player is selected directly, even if the sprite is dead. */
    if (ud.multimode < 2) {
        *d = klabs(players[myconnectindex].oposx - s->x) +
             klabs(players[myconnectindex].oposy - s->y) +
             ((klabs(players[myconnectindex].oposz - s->z + (28 << 8))) >> 4);
        return myconnectindex;
    }

    closest = 0x7fffffff;
    closest_player = 0;

    for (j = connecthead; j >= 0; j = connectpoint2[j]) {
        x = klabs(players[j].oposx - s->x) + klabs(players[j].oposy - s->y) +
            ((klabs(players[j].oposz - s->z + (28 << 8))) >> 4);
        if (x < closest && sprites[players[j].i].extra > 0) {
            closest_player = j;
            closest = x;
        }
    }

    *d = closest;
    return closest_player;
}

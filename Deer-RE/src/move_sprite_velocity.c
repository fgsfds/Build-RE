/*
 * Adapted from NBlood/Redneck-Rampage-RE actors1.c, actor update helpers.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/gamedef2.c
 */
#include "MOTION.H"

short move_sprite_velocity(short i, unsigned long cliptype)
{
    struct sprite_record *s;
    long movetype;

    s = &sprites[i];

    movetype =
        move_sprite_engine(i, (s->xvel * (sintable[(s->ang + 512) & 2047])) >> 14,
                           (s->xvel * (sintable[s->ang & 2047])) >> 14, s->zvel, cliptype);

    return (movetype == 0);
}

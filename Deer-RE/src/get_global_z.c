/*
 * Adapted from NBlood/Redneck-Rampage-RE gamedef1.c, vertical movement and script tokenization.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/gamedef1.c
 */

#include "MOTION.H"

short badguy(struct sprite_record *);
#pragma aux badguy modify exact [eax]
short move_sprite_velocity(short, unsigned long);
#pragma aux move_sprite_velocity modify exact [eax]

void get_global_z(short i)
{
    long hz, lz, zr;
    struct sprite_record *s = &sprites[i];
    if (s->statnum == 10 || s->statnum == 6 || s->statnum == 2 || s->statnum == 1 ||
        s->statnum == 4) {
        if (s->statnum == 4)
            zr = 4;
        else
            zr = 127;
        getzrange(s->x, s->y, s->z - 256, s->sectnum, &hittype[i].ceilingz, &hz,
                  &hittype[i].floorz, &lz, zr, 0x10001);
        if ((lz & 0xc000) == 0xc000 && (sprites[lz & 4095].cstat & 48) == 0) {
            lz &= 4095;
            if (badguy(&sprites[lz]) && sprites[lz].pal != 1) {
                if (s->statnum != 4) {
                    hittype[i].dispicnum = -4;
                    s->xvel = -256;
                    move_sprite_velocity(i, 0x10001);
                }
            } else if (sprites[lz].picnum == 3845 && badguy(s)) {
                hittype[i].dispicnum = -4;
                s->xvel = -256;
                move_sprite_velocity(i, 0x10001);
            } else if (s->statnum == 4 && sprites[lz].picnum == 3845 && s->owner == lz) {
                hittype[i].ceilingz = sectors[s->sectnum].ceilingz;
                hittype[i].floorz = sectors[s->sectnum].floorz;
            }
        }
    } else {
        hittype[i].ceilingz = sectors[s->sectnum].ceilingz;
        hittype[i].floorz = sectors[s->sectnum].floorz;
    }
}

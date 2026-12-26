/*
 * Adapted from NBlood/Redneck-Rampage-RE game3.c, helpers.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/game3.c
 */
#include "MOTION.H"
#include "SPAWN.H"

extern int *actor_scripts[9216];
extern unsigned char show2d_sectors[128], show2d_sprites[512];
extern const char sprite_limit_error[];

int insert_sprite(int, int);
#pragma aux insert_sprite modify exact [eax ecx edx]
void game_exit(const char *);
#pragma aux game_exit modify exact [eax]

short egs(short whatsect, int s_x, int s_y, int s_z, short s_pn, signed char s_s,
          signed char s_xr, signed char s_yr, short s_a, short s_ve, int s_zv, short s_ow,
          signed char s_ss)
{
    short i;
    struct sprite_record *s;
    if (s_ow < 0)
        return 0;
    i = insert_sprite(whatsect, s_ss);
    if (i < 0)
        game_exit(sprite_limit_error);
    hittype[i].bposx = s_x;
    hittype[i].bposy = s_y;
    hittype[i].bposz = s_z;
    s = &sprites[i];
    s->x = s_x;
    s->y = s_y;
    s->z = s_z;
    s->cstat = 0;
    s->picnum = s_pn;
    s->shade = s_s;
    s->xrepeat = s_xr;
    s->yrepeat = s_yr;
    s->pal = 0;
    s->ang = s_a;
    s->xvel = s_ve;
    s->zvel = s_zv;
    s->owner = s_ow;
    s->xoffset = 0;
    s->yoffset = 0;
    s->yvel = 0;
    s->clipdist = 0;
    s->pal = 0;
    s->lotag = 0;
    hittype[i].picnum = sprites[s_ow].picnum;
    hittype[i].lastvx = 0;
    hittype[i].lastvy = 0;
    hittype[i].timetosleep = 0;
    hittype[i].actorstayput = -1;
    hittype[i].extra = -1;
    hittype[i].owner = s_ow;
    hittype[i].cgg = 0;
    hittype[i].movflag = 0;
    hittype[i].tempang = 0;
    hittype[i].dispicnum = 0;
    hittype[i].floorz = hittype[s_ow].floorz;
    hittype[i].ceilingz = hittype[s_ow].ceilingz;
    hittype[i].temp_data[0] = hittype[i].temp_data[2] = hittype[i].temp_data[3] =
        hittype[i].temp_data[5] = 0;
    if (actor_scripts[s_pn]) {
        s->extra = *actor_scripts[s_pn];
        hittype[i].temp_data[4] = actor_scripts[s_pn][1];
        hittype[i].temp_data[1] = actor_scripts[s_pn][2];
        s->hitag = actor_scripts[s_pn][3];
    } else {
        hittype[i].temp_data[1] = hittype[i].temp_data[4] = 0;
        s->extra = 0;
        s->hitag = 0;
    }
    if (show2d_sectors[sprites[i].sectnum >> 3] & (1 << (sprites[i].sectnum & 7)))
        show2d_sprites[i >> 3] |= 1 << (i & 7);
    else
        show2d_sprites[i >> 3] &= ~(1 << (i & 7));
    return i;
}

//-------------------------------------------------------------------------
/*
Copyright (C) 1996, 2003 - 3D Realms Entertainment
Copyright (C) 2000, 2003 - Matt Saettler (EDuke Enhancements)

This file is part of Enhanced Duke Nukem 3D version 1.5 - Atomic Edition

Duke Nukem 3D is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License
as published by the Free Software Foundation; either version 2
of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.

Original Source: 1996 - Todd Replogle
Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms

EDuke enhancements integrated: 04/13/2003 - Matt Saettler

Note: EDuke source was in transition.  Changes are in-progress in the
source as it is released.

*/
//-------------------------------------------------------------------------

/* EPB adaptation of GAME.C locator lookup, sprite creation and switches. */
#include "actors.h"

#define APLAYER 532
#define LOCATORS 6
#define MAXSPRITES 4096

/* Compute the DOS address first. The nearest-locator caller passes -1. */
#define SPRITE_AT(index) ((spritetype *)((unsigned long)sprite + (index) * sizeof(spritetype)))
#define HIT_AT(index) ((struct weaponhit *)((unsigned long)hittype + (index) * sizeof(struct weaponhit)))

#define PN sprite[i].picnum
#define SLT sprite[i].lotag
#define SECT sprite[i].sectnum
#define T1 hittype[i].temp_data[0]
#define T2 hittype[i].temp_data[1]
#define T3 hittype[i].temp_data[2]
#define T4 hittype[i].temp_data[3]
#define T5 hittype[i].temp_data[4]
#define T6 hittype[i].temp_data[5]

#define ACCESSSWITCH 130
#define SLOTDOOR 132
#define LIGHTSWITCH 134
#define SPACEDOORSWITCH 136
#define SPACELIGHTSWITCH 138
#define FRANKENSTINESWITCH 140
#define MULTISWITCH 146
#define DIPSWITCH 162
#define DIPSWITCH2 164
#define TECHSWITCH 166
#define DIPSWITCH3 168
#define ACCESSSWITCH2 170
#define LIGHTSWITCH2 712
#define POWERSWITCH1 860
#define LOCKSWITCH1 862
#define POWERSWITCH2 864
#define HANDSWITCH 1111
#define PULLSWITCH 1122
#define ALIENSWITCH 1142
#define HANDPRINTSWITCH 1155

extern long *actorscrptr[];
extern unsigned char show2dsector[], show2dsprite[];
extern char sprite_limit[];
extern short insertsprite(short, short);
extern void gameexit(char *);
extern long ldist(spritetype *, spritetype *);

#ifdef GAME_UPDATE
/* In the update the sector argument is ignored. Match the first
 * uncolored locator by slot number instead of following status 7. */
short LocateTheLocator(short tag, short sn)
{
    short i;
    i = 0;
    while (i < MAXSPRITES) {
        if (sprite[i].lotag == tag && sprite[i].picnum == LOCATORS && sprite[i].pal == 0)
            return i;
        ++i;
    }
    return -1;
}

/* The two distance constants differ in the update. A closest distance
 * of 20001 returns -1. If no colored marker exists, Watcom returns
 * the incoming DI. Leave selected unassigned on that path. */
short nearest_locator(short n, short sn)
{
    short i, selected;
    int closest = 200001;
    short distance;
    for (i = 0; i < MAXSPRITES; i++) {
        if (sprite[i].picnum == LOCATORS && (sprite[i].pal == 1 || sprite[i].pal == 2)) {
            distance = (short)ldist(SPRITE_AT(sn), &sprite[i]);
            if (closest > distance) {
                selected = i;
                closest = distance;
            }
        }
    }
    if (closest == 20001)
        return -1;
    return selected;
}
#else
short LocateTheLocator(short n, short sn)
{
    short i;

    i = headspritestat[7];
    while (i >= 0) {
        if ((sn == -1 || sn == SECT) && n == SLT)
            return i;
        i = nextspritestat[i];
    }
    return -1;
}

#endif

short EGS(short whatsect, long s_x, long s_y, long s_z, short s_pn, signed char s_s,
          signed char s_xr, signed char s_yr, short s_a, short s_ve, long s_zv, short s_ow,
          signed char s_ss)
{
    short i;
    spritetype *s;

    i = insertsprite(whatsect, s_ss);

    if (i < 0)
        gameexit(sprite_limit);

    hittype[i].bposx = s_x;
    hittype[i].bposy = s_y;
    hittype[i].bposz = s_z;

    s = &sprite[i];

    s->x = s_x;
    s->y = s_y;
    s->z = s_z;
    s->cstat = 0;
    s->picnum = s_pn;
    s->shade = s_s;
    s->xrepeat = s_xr;
    s->yrepeat = s_yr;
    s->pal = 0;

    /* Tile 17 gets fixed dimensions. The script pass below overwrites extra. */
    if (s->picnum == 17) {
        s->extra = 40;
        s->xrepeat = 30;
        s->yrepeat = 30;
    }
    s->ang = s_a;
    s->xvel = s_ve;
    s->zvel = s_zv;
    s->owner = s_ow;
    s->xoffset = 0;
    s->yoffset = 0;
    if (s->picnum == APLAYER) {
#ifdef GAME_UPDATE
        s->xrepeat = 26;
        s->yrepeat = 32;
#else
        s->xrepeat = 36;
        s->yrepeat = 42;
#endif
    }
    s->yvel = 0;
    s->clipdist = 0;
    s->pal = 0;
    s->lotag = 0;

    hittype[i].picnum = SPRITE_AT(s_ow)->picnum;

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
    hittype[i].floorz = HIT_AT(s_ow)->floorz;
    hittype[i].ceilingz = HIT_AT(s_ow)->ceilingz;

    T1 = T3 = T4 = T6 = 0;
    if (actorscrptr[s_pn]) {
        s->extra = *actorscrptr[s_pn];
        T5 = *(actorscrptr[s_pn] + 1);
        T2 = *(actorscrptr[s_pn] + 2);
        s->hitag = *(actorscrptr[s_pn] + 3);
    } else {
        T2 = T5 = 0;
        s->extra = 0;
        s->hitag = 0;
    }

    if (show2dsector[SECT >> 3] & (1 << (SECT & 7)))
        show2dsprite[i >> 3] |= (1 << (i & 7));
    else
        show2dsprite[i >> 3] &= ~(1 << (i & 7));

    return i;
}

char wallswitchcheck(short i)
{
    switch (PN) {
    case HANDPRINTSWITCH:
    case HANDPRINTSWITCH + 1:
    case ALIENSWITCH:
    case ALIENSWITCH + 1:
    case MULTISWITCH:
    case MULTISWITCH + 1:
    case MULTISWITCH + 2:
    case MULTISWITCH + 3:
    case ACCESSSWITCH:
    case ACCESSSWITCH2:
    case PULLSWITCH:
    case PULLSWITCH + 1:
    case HANDSWITCH:
    case HANDSWITCH + 1:
    case SLOTDOOR:
    case SLOTDOOR + 1:
    case LIGHTSWITCH:
    case LIGHTSWITCH + 1:
    case SPACELIGHTSWITCH:
    case SPACELIGHTSWITCH + 1:
    case SPACEDOORSWITCH:
    case SPACEDOORSWITCH + 1:
    case FRANKENSTINESWITCH:
    case FRANKENSTINESWITCH + 1:
    case LIGHTSWITCH2:
    case LIGHTSWITCH2 + 1:
    case POWERSWITCH1:
    case POWERSWITCH1 + 1:
    case LOCKSWITCH1:
    case LOCKSWITCH1 + 1:
    case POWERSWITCH2:
    case POWERSWITCH2 + 1:
    case DIPSWITCH:
    case DIPSWITCH + 1:
    case DIPSWITCH2:
    case DIPSWITCH2 + 1:
    case TECHSWITCH:
    case TECHSWITCH + 1:
    case DIPSWITCH3:
    case DIPSWITCH3 + 1:
        return 1;
    }
    return 0;
}

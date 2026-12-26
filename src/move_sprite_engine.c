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

#define TICSPERFRAME 4
#define TRAND krand()
extern short tilesizy[9216];
short badguy(struct sprite_record *);
#pragma aux badguy modify exact [eax]
int krand(void);
#pragma aux krand modify exact [eax]
int setsprite(short, long, long, long);
#pragma aux setsprite modify exact [eax ebx ecx edx]
int changespritesect(short, short);
#pragma aux changespritesect modify exact [eax edx]
int clipmove(long *, long *, long *, short *, long, long, long, long, long, unsigned);
#pragma aux clipmove modify exact [eax ebx ecx edx]

int move_sprite_engine(short spritenum, long xchange, long ychange, long zchange,
                       unsigned long cliptype)
{
    long daz, h, oldx, oldy;
    short retval, dasectnum, a, cd;
    char bg;

    bg = badguy(&sprites[spritenum]);

    if (sprites[spritenum].statnum == 5 || (bg && sprites[spritenum].xrepeat < 4)) {
        sprites[spritenum].x += (xchange * TICSPERFRAME) >> 2;
        sprites[spritenum].y += (ychange * TICSPERFRAME) >> 2;
        sprites[spritenum].z += (zchange * TICSPERFRAME) >> 2;
        if (bg)
            setsprite(spritenum, sprites[spritenum].x, sprites[spritenum].y,
                      sprites[spritenum].z);
        return 0;
    }

    dasectnum = sprites[spritenum].sectnum;

    daz = sprites[spritenum].z;
    h = ((tilesizy[sprites[spritenum].picnum] * sprites[spritenum].yrepeat) << 1);
    daz -= h;

    /* Large actors need a wider clipping radius. */
    if (bg) {
        oldx = sprites[spritenum].x;
        oldy = sprites[spritenum].y;

        if (sprites[spritenum].xrepeat > 60)
            retval =
                clipmove(&sprites[spritenum].x, &sprites[spritenum].y, &daz, &dasectnum,
                         ((xchange * TICSPERFRAME) << 11), ((ychange * TICSPERFRAME) << 11),
                         1024L, (4 << 8), (4 << 8), cliptype);
        else {
            cd = 192L;
            retval =
                clipmove(&sprites[spritenum].x, &sprites[spritenum].y, &daz, &dasectnum,
                         ((xchange * TICSPERFRAME) << 11), ((ychange * TICSPERFRAME) << 11), cd,
                         (4 << 8), (4 << 8), cliptype);
        }

        /* Reject a move outside the allowed sector and restore the position. */
        if (dasectnum < 0 ||
            (dasectnum >= 0 && (hittype[spritenum].actorstayput >= 0 &&
                                hittype[spritenum].actorstayput != dasectnum))) {
            sprites[spritenum].x = oldx;
            sprites[spritenum].y = oldy;
            if (sectors[dasectnum].lotag == 1)
                sprites[spritenum].ang = (TRAND & 2047);
            else if ((hittype[spritenum].temp_data[0] & 3) == 1)
                sprites[spritenum].ang = (TRAND & 2047);
            setsprite(spritenum, oldx, oldy, sprites[spritenum].z);
            if (dasectnum < 0)
                dasectnum = 0;
            return (16384 + dasectnum);
        }
        if ((retval & 49152) >= 32768 && (hittype[spritenum].cgg == 0))
            sprites[spritenum].ang += 768;
    } else {
        if (sprites[spritenum].statnum == 4)
            retval =
                clipmove(&sprites[spritenum].x, &sprites[spritenum].y, &daz, &dasectnum,
                         ((xchange * TICSPERFRAME) << 11), ((ychange * TICSPERFRAME) << 11), 8L,
                         (4 << 8), (4 << 8), cliptype);
        else
            retval =
                clipmove(&sprites[spritenum].x, &sprites[spritenum].y, &daz, &dasectnum,
                         ((xchange * TICSPERFRAME) << 11), ((ychange * TICSPERFRAME) << 11),
                         128L, (4 << 8), (4 << 8), cliptype);
    }

    if (dasectnum >= 0)
        if ((dasectnum != sprites[spritenum].sectnum))
            changespritesect(spritenum, dasectnum);
    daz = sprites[spritenum].z + ((zchange * TICSPERFRAME) >> 3);
    if ((daz > hittype[spritenum].ceilingz) && (daz <= hittype[spritenum].floorz))
        sprites[spritenum].z = daz;
    else if (retval == 0)
        return (16384 + dasectnum);

    return (retval);
}

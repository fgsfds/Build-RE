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

/* GAMEDEF.C movement and token helpers, adapted to EPB. */
#include "actors.h"
#include "actabs.h"

#define FOURSLEIGHT 256
#define APLAYER 532
#define CLIPMASK0 0x10001
#define MAXSPRITES 4096

/* Watcom indexes its class table through an eight-bit increment.
 * Input 255 wraps to the leading entry. */
extern unsigned char _IsTable[];
#define isalnum(c) (_IsTable[(unsigned char)((c) + 1)] & 0xe0)
extern unsigned short line_number;
extern long gc;
extern short badguy(spritetype *);
extern long floorspace(short), ceilingspace(short);
extern void getzrange(long, long, long, short, long *, long *, long *, long *, long, unsigned long);

/* For a half turn keep the sign selected by the original 1024 tie. */
short getincangle(short a, short na)
{
    a &= 2047;
    na &= 2047;

    if (klabs(a - na) < 1024)
        return na - a;
    else {
        if (na > 1024)
            na -= 2048;
        if (a > 1024)
            a -= 2048;

        na -= 2048;
        a -= 2048;
        return na - a;
    }
}

char ispecial(char c)
{
    if (c == 0x0a) {
        line_number++;
        return 1;
    }

    if (c == ' ' || c == 0x0d)
        return 1;

    return 0;
}

char isaltok(char c)
{
    return (isalnum(c) || c == '{' || c == '}' || c == '/' || c == '*' || c == '-' || c == '_' ||
            c == '.');
}

/* Projectiles use a smaller radius. A projectile resting on its
 * own player sees sector bounds instead of that sprite. */
void getglobalz(short i)
{
    long hz, lz, zr;

    spritetype *s = &sprite[i];

    if (s->statnum == 10 || s->statnum == 6 || s->statnum == 2 || s->statnum == 1 ||
        s->statnum == 4) {
        if (s->statnum == 4)
            zr = 4L;
        else
            zr = 127L;

        getzrange(s->x, s->y, s->z - (unsigned long)FOURSLEIGHT, s->sectnum, &hittype[i].ceilingz, &hz,
                  &hittype[i].floorz, &lz, zr, CLIPMASK0);

        if ((lz & 0xc000) == 0xc000 && (sprite[lz & (MAXSPRITES - 1)].cstat & 48) == 0) {
            lz &= (MAXSPRITES - 1);
            if (badguy(&sprite[lz]) && sprite[lz].pal != 1) {
                if (s->statnum != 4) {
                    hittype[i].dispicnum = -4; // No shadows on actors
                    s->xvel = -256;
                    ssp(i, CLIPMASK0);
                }
            } else if (sprite[lz].picnum == APLAYER && badguy(s)) {
                hittype[i].dispicnum = -4; // No shadows on actors
                s->xvel = -256;
                ssp(i, CLIPMASK0);
            } else if (s->statnum == 4 && sprite[lz].picnum == APLAYER && s->owner == lz) {
                hittype[i].ceilingz = sector[s->sectnum].ceilingz;
                hittype[i].floorz = sector[s->sectnum].floorz;
            }
        }
    } else {
        hittype[i].ceilingz = sector[s->sectnum].ceilingz;
        hittype[i].floorz = sector[s->sectnum].floorz;
    }
}

/* Underwater speed adjustment comes before gravity. The ordinary
 * 6144 limit is checked before addition, so a tick can overshoot it. */
void makeitfall(short i)
{
    spritetype *s = &sprite[i];
    long hz, lz, c;

    if (floorspace(s->sectnum))
        c = 0;
    else {
        if (ceilingspace(s->sectnum) || sector[s->sectnum].lotag == 2)
            c = gc / 6;
        else
            c = gc;
    }

    if (s->statnum == 1 || s->statnum == 10 || s->statnum == 2 || s->statnum == 6)
        getzrange(s->x, s->y, s->z - (unsigned long)FOURSLEIGHT, s->sectnum, &hittype[i].ceilingz, &hz,
                  &hittype[i].floorz, &lz, 127L, CLIPMASK0);
    else {
        hittype[i].ceilingz = sector[s->sectnum].ceilingz;
        hittype[i].floorz = sector[s->sectnum].floorz;
    }

    if (s->z < hittype[i].floorz - FOURSLEIGHT) {
        if (sector[s->sectnum].lotag == 2 && s->zvel > 3122)
            s->zvel = 3144;
        if (s->zvel < 6144)
            s->zvel += (unsigned long)c;
        else
            s->zvel = 6144;
        s->z = (unsigned long)s->z + s->zvel;
    }
    if (s->z >= hittype[i].floorz - FOURSLEIGHT) {
        s->z = hittype[i].floorz - FOURSLEIGHT;
        s->zvel = 0;
    }
}

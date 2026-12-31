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

/* EPB adaptation of GAME.C sector search, chase camera and background. */
#include "roomview.h"
#include "actabs.h"
#include "actmul.h"
#include "actscale.h"
#include "viewmath.h"

#define CLIPMASK1 0x1000040

extern short numsectors;
extern long cameradist, cameraclock;
extern unsigned char ready2send, mmain_colors[];
extern long recstat, coop, multimode, ydim, current_menu, background_ready;

extern int inside(long, long, short);
extern int hitscan(long, long, long, short, long, long, long, short *, short *, short *, long *,
                   long *, long *, unsigned long);
extern void nextpage(void), palto(char, char, char, long);

/* Test the original sector first, then portals in wall order. The fallback
 * scans the map in reverse, so overlapping sectors can give different hits. */
void updatesectorz(long x, long y, long z, short *sectnum)
{
    walltype *wal;
    long i, j, cz, fz;

    getzsofslope(*sectnum, x, y, &cz, &fz);
    if ((z >= cz) && (z <= fz))
        if (inside(x, y, *sectnum) != 0)
            return;

    if ((*sectnum >= 0) && (*sectnum < numsectors)) {
        wal = &wall[sector[*sectnum].wallptr];
        j = sector[*sectnum].wallnum;
        do {
            i = wal->nextsector;
            if (i >= 0) {
                getzsofslope(i, x, y, &cz, &fz);
                if ((z >= cz) && (z <= fz))
                    if (inside(x, y, (short)i) == 1) {
                        *sectnum = i;
                        return;
                    }
            }
            wal++;
            j--;
        } while (j != 0);
    }

    for (i = numsectors - 1; i >= 0; i--) {
        getzsofslope(i, x, y, &cz, &fz);
        if ((z >= cz) && (z <= fz))
            if (inside(x, y, (short)i) == 1) {
                *sectnum = i;
                return;
            }
    }

    *sectnum = -1;
}

void view(struct Player *pp, long *vx, long *vy, long *vz, short *vsectnum, short ang, short horiz)
{
    spritetype *sp;
    long i, nx, ny, nz, hx, hy, hitx, hity, hitz;
    short bakcstat, hitsect, hitwall, hitsprite, daang;

    nx = (sintable[(ang + 1536) & 2047] >> 4);
    ny = (sintable[(ang + 1024) & 2047] >> 4);
    nz = (horiz - 100) * 128;

    sp = &sprite[pp->i];

    bakcstat = sp->cstat;
    /* Keep the trace from hitting the player. */
    sp->cstat &= (short)~0x101;

    updatesectorz(*vx, *vy, *vz, vsectnum);
    hitscan(*vx, *vy, *vz, *vsectnum, nx, ny, nz, &hitsect, &hitwall, &hitsprite, &hitx, &hity,
            &hitz, CLIPMASK1);

    if (*vsectnum < 0) {
        sp->cstat = bakcstat;
        return;
    }

    hx = DELTA(hitx, *vx);
    hy = DELTA(hity, *vy);
    if (klabs(nx) + klabs(ny) > klabs(hx) + klabs(hy)) {
        *vsectnum = hitsect;
        if (hitwall >= 0) {
            daang = getangle(DELTA(wall[wall[hitwall].point2].x, wall[hitwall].x),
                             DELTA(wall[wall[hitwall].point2].y, wall[hitwall].y));

            i = nx * sintable[daang] + ny * sintable[(daang + 1536) & 2047];
            if (klabs(nx) > klabs(ny))
                hx = DELTA(hx, mulscale28(nx, i));
            else
                hy = DELTA(hy, mulscale28(ny, i));
        } else if (hitsprite < 0) {
            if (klabs(nx) > klabs(ny))
                hx = DELTA(hx, nx >> 5);
            else
                hy = DELTA(hy, ny >> 5);
        }
        if (klabs(nx) > klabs(ny))
            i = divscale16(hx, nx);
        else
            i = divscale16(hy, ny);
        if (i < cameradist)
            cameradist = i;
    }
    *vx = SUM(*vx, mulscale16(nx, cameradist));
    *vy = SUM(*vy, mulscale16(ny, cameradist));
    *vz = SUM(*vz, mulscale16(nz, cameradist));

    cameradist = min(SUM(cameradist, (totalclock - (unsigned long)cameraclock) << 10), 65536);
    cameraclock = totalclock;

    updatesectorz(*vx, *vy, *vz, vsectnum);

    sp->cstat = bakcstat;
}

/* EPB retains the Build scale calls for the player strip and status bar.
 * No artwork is drawn here. The first page flip installs the menu palette. */
void drawbackground(void)
{
    if (ready2send || recstat == 2) {
        if (coop != 1) {
            if (multimode > 1)
                (void)scale(ydim, 8, 200);
            if (multimode > 4)
                (void)scale(ydim, 8, 200);
        }
        if (screen_size >= 8)
            (void)scale(ydim, 166, 200);
    }
    if (!background_ready) {
        background_ready++;
        ps[myconnectindex].palette = mmain_colors;
    }
    nextpage();
    palto(0, 0, 0, 48);
    if (!current_menu)
        ps[myconnectindex].palette = mmain_colors;
}

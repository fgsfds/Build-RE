//-------------------------------------------------------------------------
/*
Copyright (C) 1996, 2003 - 3D Realms Entertainment

This file is part of Duke Nukem 3D version 1.5 - Atomic Edition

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
*/
//-------------------------------------------------------------------------

/* EPB adaptation of palto and drawoverheadmap from MENUES.C.
 * This image uses 32-bit coordinate wrap and unsigned plain char. */
#include "player.h"
#include "world.h"
#include "mapmath.h"

#define LASERLINE 2567
#define APLAYERTOP 1400

extern long brightness, yxaspect, xdim, ydim, coop;
extern long windowx1, windowy1, windowx2, windowy2;
extern short numsectors, myconnectindex, screenpeek;
extern short connecthead, connectpoint2[], headspritesect[], nextspritesect[];
extern short sintable[], tilesizx[], tilesizy[];
extern long picanm[];
extern volatile long totalclock;
extern unsigned char show2dsector[], scrollmode, vidoption, vgacompatible;
extern void setbrightness(long, unsigned char *);
extern void drawline256(long, long, long, long, int);
/* The map passes 32-bit arguments for the angle, tile, shade and flags. */
extern void map_player(long, long, long, int, int, int, int, int, long, long, long, long);

#pragma aux map_player "rotatesprite_";

/* Blend the local player's 256 RGB triplets. Strength 64 reaches the target.
 * Bit 7 suppresses the VGA retrace wait. */
#define PALETTE(index) (ps[myconnectindex].palette[(index)])
#define MIX(index, channel)                                                                        \
    (PALETTE(index) + (((long)(channel) - PALETTE(index)) * (strength & 127) >> 6))

void palto(char r, char g, char b, long strength)
{
    int i;
    unsigned char blended[768];

    for (i = 0; i < 768; i += 3) {
        blended[i] = MIX(i, r);
        blended[i + 1] = MIX(i + 1, g);
        blended[i + 2] = MIX(i + 2, b);
    }
    if (!(strength & 128) && (vidoption != 1 || vgacompatible == 1))
        limitrate();
    setbrightness(brightness >> 2, blended);
}

/* Map coordinates use 12 fractional bits. Wall and sprite lines combine
 * two products before shifting. Player icons shift each product first. */
#define DELTA(a, b) ((long)((a) - (unsigned long)(b)))
#define MAP_X(dx, dy) dmulscale16((dx), xvect, DELTA(0, dy), yvect)
#define MAP_Y(dx, dy) dmulscale16((dy), xvect2, (dx), yvect2)
#define CENTER_X(x) ((long)((x) + ((unsigned long)xdim << 11)))
#define CENTER_Y(y) ((long)((y) + ((unsigned long)ydim << 11)))

void drawoverheadmap(long cposx, long cposy, long czoom, short cang)
{
    long i, j, k, l, x1, y1, x2, y2, x3, y3, x4, y4, ox, oy, xoff, yoff;
    long dax, day, cosang, sinang, xspan, yspan, sprx, spry;
    long xrepeat, yrepeat, z1, z2, startwall, endwall, tilenum, daang;
    long xvect, yvect, xvect2, yvect2;
    short p;
    char col;
    walltype *wal, *wal2;
    spritetype *spr;

    xvect = sintable[(-cang) & 2047] * (unsigned long)czoom;
    yvect = sintable[(1536 - cang) & 2047] * (unsigned long)czoom;
    xvect2 = mulscale16(xvect, yxaspect);
    yvect2 = mulscale16(yvect, yxaspect);

    /* Portals crossing into unseen sectors. The earlier color test remains
     * in the executable, though only color 24 reaches drawline256. */
    for (i = 0; i < numsectors; i++) {
        if (!(show2dsector[i >> 3] & (1 << (i & 7))))
            continue;

        startwall = sector[i].wallptr;
        endwall = sector[i].wallptr + sector[i].wallnum;

        z1 = sector[i].ceilingz;
        z2 = sector[i].floorz;

        for (j = startwall, wal = &wall[startwall]; j < endwall; j++, wal++) {
            k = wal->nextwall;
            if (k < 0)
                continue;

            if (sector[wal->nextsector].ceilingz == z1 && sector[wal->nextsector].floorz == z2 &&
                !((wal->cstat | wall[wal->nextwall].cstat) & (16 + 32)))
                continue;

            col = 139;
            if ((wal->cstat | wall[wal->nextwall].cstat) & 1)
                col = 234;

            if (!(show2dsector[wal->nextsector >> 3] & (1 << (wal->nextsector & 7))))
                col = 24;
            else
                continue;

            ox = DELTA(wal->x, cposx);
            oy = DELTA(wal->y, cposy);
            x1 = CENTER_X(MAP_X(ox, oy));
            y1 = CENTER_Y(MAP_Y(ox, oy));

            wal2 = &wall[wal->point2];
            ox = DELTA(wal2->x, cposx);
            oy = DELTA(wal2->y, cposy);
            x2 = CENTER_X(MAP_X(ox, oy));
            y2 = CENTER_Y(MAP_Y(ox, oy));

            drawline256(x1, y1, x2, y2, col);
        }
    }

    /* The first sprite exclusion uses the viewed player. The original
     * reuses k for tile offsets, changing the exclusion for later sprites. */
    k = ps[screenpeek].i;
    for (i = 0; i < numsectors; i++) {
        if (!(show2dsector[i >> 3] & (1 << (i & 7))))
            continue;
        for (j = headspritesect[i]; j >= 0; j = nextspritesect[j]) {
            spr = &sprite[j];

            if (j == k || (spr->cstat & 0x8000) || spr->cstat == 257 || spr->xrepeat == 0)
                continue;

            col = 71;
            if (spr->cstat & 1)
                col = 234;

            sprx = spr->x;
            spry = spr->y;

            if (!(spr->cstat & 257))
                continue;
            switch (spr->cstat & 48) {
            case 16: /* Wall-aligned laser */
                if (spr->picnum == LASERLINE) {
                    x1 = sprx;
                    y1 = spry;
                    tilenum = spr->picnum;
                    xoff =
                        (long)((signed char)((picanm[tilenum] >> 8) & 255)) + ((long)spr->xoffset);
                    if ((spr->cstat & 4) > 0)
                        xoff = -xoff;
                    k = spr->ang;
                    l = spr->xrepeat;
                    dax = sintable[k & 2047] * l;
                    day = sintable[(k + 1536) & 2047] * l;
                    l = tilesizx[tilenum];
                    k = (l >> 1) + xoff;
                    x1 -= (unsigned long)mulscale16(dax, k);
                    x2 = x1 + (unsigned long)mulscale16(dax, l);
                    y1 -= (unsigned long)mulscale16(day, k);
                    y2 = y1 + (unsigned long)mulscale16(day, l);

                    ox = DELTA(x1, cposx);
                    oy = DELTA(y1, cposy);
                    x1 = MAP_X(ox, oy);
                    y1 = MAP_Y(ox, oy);

                    ox = DELTA(x2, cposx);
                    oy = DELTA(y2, cposy);
                    x2 = MAP_X(ox, oy);
                    y2 = MAP_Y(ox, oy);

                    drawline256(CENTER_X(x1), CENTER_Y(y1), CENTER_X(x2), CENTER_Y(y2), col);
                }
                break;

            case 32: /* Floor-aligned sprite */
                tilenum = spr->picnum;
                xoff = (long)((signed char)((picanm[tilenum] >> 8) & 255)) + ((long)spr->xoffset);
                yoff = (long)((signed char)((picanm[tilenum] >> 16) & 255)) + ((long)spr->yoffset);
                if ((spr->cstat & 4) > 0)
                    xoff = -xoff;
                if ((spr->cstat & 8) > 0)
                    yoff = -yoff;

                k = spr->ang;
                cosang = sintable[(k + 512) & 2047];
                sinang = sintable[k];
                xspan = tilesizx[tilenum];
                xrepeat = spr->xrepeat;
                yspan = tilesizy[tilenum];
                yrepeat = spr->yrepeat;

                dax = ((xspan >> 1) + xoff) * xrepeat;
                day = ((yspan >> 1) + yoff) * yrepeat;
                x1 = (unsigned long)sprx + dmulscale16(sinang, dax, cosang, day);
                y1 = (unsigned long)spry + dmulscale16(sinang, day, -cosang, dax);
                l = xspan * xrepeat;
                x2 = (unsigned long)x1 - mulscale16(sinang, l);
                y2 = (unsigned long)y1 + mulscale16(cosang, l);
                l = yspan * yrepeat;
                k = -mulscale16(cosang, l);
                x3 = x2 + (unsigned long)k;
                x4 = x1 + (unsigned long)k;
                k = -mulscale16(sinang, l);
                y3 = y2 + (unsigned long)k;
                y4 = y1 + (unsigned long)k;

                ox = DELTA(x1, cposx);
                oy = DELTA(y1, cposy);
                x1 = MAP_X(ox, oy);
                y1 = MAP_Y(ox, oy);

                ox = DELTA(x2, cposx);
                oy = DELTA(y2, cposy);
                x2 = MAP_X(ox, oy);
                y2 = MAP_Y(ox, oy);

                ox = DELTA(x3, cposx);
                oy = DELTA(y3, cposy);
                x3 = MAP_X(ox, oy);
                y3 = MAP_Y(ox, oy);

                ox = DELTA(x4, cposx);
                oy = DELTA(y4, cposy);
                x4 = MAP_X(ox, oy);
                y4 = MAP_Y(ox, oy);

                drawline256(CENTER_X(x1), CENTER_Y(y1), CENTER_X(x2), CENTER_Y(y2), col);
                drawline256(CENTER_X(x2), CENTER_Y(y2), CENTER_X(x3), CENTER_Y(y3), col);
                drawline256(CENTER_X(x3), CENTER_Y(y3), CENTER_X(x4), CENTER_Y(y4), col);
                drawline256(CENTER_X(x4), CENTER_Y(y4), CENTER_X(x1), CENTER_Y(y1), col);
                break;
            }
        }
    }

    /* Solid walls reuse the previous endpoint when the walls connect. */
    for (i = 0; i < numsectors; i++) {
        if (!(show2dsector[i >> 3] & (1 << (i & 7))))
            continue;

        startwall = sector[i].wallptr;
        endwall = sector[i].wallptr + sector[i].wallnum;

        k = -1;
        for (j = startwall, wal = &wall[startwall]; j < endwall; j++, wal++) {
            if (wal->nextwall >= 0)
                continue;

            if (tilesizx[wal->picnum] == 0)
                continue;
            if (tilesizy[wal->picnum] == 0)
                continue;

            if (j == k) {
                x1 = x2;
                y1 = y2;
            } else {
                ox = DELTA(wal->x, cposx);
                oy = DELTA(wal->y, cposy);
                x1 = CENTER_X(MAP_X(ox, oy));
                y1 = CENTER_Y(MAP_Y(ox, oy));
            }

            k = wal->point2;
            wal2 = &wall[k];
            ox = DELTA(wal2->x, cposx);
            oy = DELTA(wal2->y, cposy);
            x2 = CENTER_X(MAP_X(ox, oy));
            y2 = CENTER_Y(MAP_Y(ox, oy));

            drawline256(x1, y1, x2, y2, 24);
        }
    }

    /* Draw the viewed player at the center unless the map is scrolling. */
    for (p = connecthead; p >= 0; p = connectpoint2[p]) {
        /* Target byte7 is scrollmode, corroborated by earlier GAME map input. */
        if (scrollmode && p == screenpeek)
            continue;

        ox = DELTA(sprite[ps[p].i].x, cposx);
        oy = DELTA(sprite[ps[p].i].y, cposy);
        daang = (sprite[ps[p].i].ang - cang) & 2047;
        if (p == screenpeek) {
            ox = 0;
            oy = 0;
            daang = 0;
        }
        x1 = DELTA(mulscale(ox, xvect, 16), mulscale(oy, yvect, 16));
        y1 = mulscale(oy, xvect2, 16) + (unsigned long)mulscale(ox, yvect2, 16);

        if (p == screenpeek || coop == 1) {
            if (sprite[ps[p].i].xvel > 16 && ps[p].on_ground)
                i = APLAYERTOP + ((totalclock >> 4) & 3);
            else
                i = APLAYERTOP;

            j = klabs(DELTA(ps[p].truefz, ps[p].posz)) >> 8;
            j = mulscale((unsigned long)czoom * (sprite[ps[p].i].yrepeat + j), yxaspect, 16);

            if (j < 22000)
                j = 22000;
            else if (j > (65536 << 1))
                j = (65536 << 1);

            map_player(((unsigned long)x1 << 4) + ((unsigned long)xdim << 15),
                       ((unsigned long)y1 << 4) + ((unsigned long)ydim << 15), j, daang, i,
                       sprite[ps[p].i].shade, sprite[ps[p].i].pal, (sprite[ps[p].i].cstat & 2) >> 1,
                       windowx1, windowy1, windowx2, windowy2);
        }
    }
}

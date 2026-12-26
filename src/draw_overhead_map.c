/*
 * Adapted from NBlood/Redneck-Rampage-RE menus3.c and PRAGMAS.H, overhead map drawing.
 * Copyright (C) 1996, 2003 - 3D Realms Entertainment
 * Copyright (C) 2017-2019 Nuke.YKT
 * Original source: 1996 - Todd Replogle, Ken Silverman.
 * Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms.
 *
 * This file is free software under the GNU General Public License,
 * version 2 or (at your option) any later version.
 * Distributed without any warranty, including MERCHANTABILITY or FITNESS
 * FOR A PARTICULAR PURPOSE. See GPL-2.0.TXT for the license.
 *
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/menus3.c
 * Fixed-point helpers: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/PRAGMAS.H
 */

#include "WEAPONS.H"
#include "WALL.H"

#define APLAYERTOP 3840
#define RRTILE7169 7169
#define RRTILE7191 7191

extern long yxaspect, xdim, ydim, picanm[9216];
extern short tilesizx[9216], tilesizy[9216];
extern short headspritesect[1025], nextspritesect[4096];
extern short headspritestat[1025], nextspritestat[4096];
extern short connecthead, connectpoint2[16], screenpeek;
extern char show2dsector[128], scroll_mode;
extern int coop;
void draw_line(long, long, long, long, unsigned char);
#pragma aux draw_line modify exact [eax ebx ecx edx]
long mulscale(long,long,long);
#pragma aux mulscale = "imul edx" "shrd eax,edx,cl" parm nomemory [eax][edx][ecx] value [eax] modify exact [eax edx];
long mulscale16(long,long);
#pragma aux mulscale16 = "imul edx" "shrd eax,edx,16" parm nomemory [eax][edx] value [eax] modify exact [eax edx];
long dmulscale16(long,long,long,long);
#pragma aux dmulscale16 = "imul edx" "mov ebx,eax" "mov eax,esi" "mov esi,edx" "imul edi" "add eax,ebx" "adc edx,esi" "shrd eax,edx,16" parm nomemory [eax][edx][esi][edi] value [eax] modify exact [eax ebx edx esi];
long klabs(long);
#pragma aux klabs = "test eax,eax" "jns abs_done" "neg eax" "abs_done:" parm nomemory [eax] value [eax] modify exact [eax];

/* SI holds the next index across the draw call. */
short next_marker(short);
#pragma aux next_marker = parm nomemory [si] value [si] modify exact nomemory [];

void draw_overhead_map(long cposx, long cposy, long czoom, short cang)
{
    /* Declaration order controls the shared projection and wall stack slots. */
    long i, j, k, x1, edge_length, y1, x2, y2, x3, y3, x4, y4;
    long ox, oy, yoff, xoff;
    long dax, day, cosang, sinang, xspan, yspan, sprx, spry;
    long xrepeat, yrepeat, z1, z2, endwall, startwall, tilenum, daang;
    long xvect, yvect, xvect2, yvect2;
    short p, nextp;
    char col;
    struct wall_record *wal, *wal2;
    struct sprite_record *spr;

    xvect = sintable[(-cang) & 2047] * czoom;
    yvect = sintable[(1536 - cang) & 2047] * czoom;
    xvect2 = mulscale16(xvect, yxaspect);
    yvect2 = mulscale16(yvect, yxaspect);

    /* Boundaries between mapped and unmapped sectors. */
    for (i = 0; i < numsectors; i++) {
        if (!(show2dsector[i >> 3] & (1 << (i & 7))))
            continue;

        startwall = sectors[i].wallptr;
        endwall = sectors[i].wallptr + sectors[i].wallnum;

        z1 = sectors[i].ceilingz;
        z2 = sectors[i].floorz;

        for (j = startwall, wal = &walls[startwall]; j < endwall; j++, wal++) {
            k = wal->nextwall;
            if (k < 0)
                continue;

            if (sectors[wal->nextsector].ceilingz == z1)
                if (sectors[wal->nextsector].floorz == z2)
                    if (((wal->cstat | walls[wal->nextwall].cstat) & (16 + 32)) == 0)
                        continue;

            col = 139; // red
            if ((wal->cstat | walls[wal->nextwall].cstat) & 1)
                col = 234; // magenta

            if (!(show2dsector[wal->nextsector >> 3] & (1 << (wal->nextsector & 7))))
                col = 24;
            else
                continue;

            ox = wal->x - cposx;
            oy = wal->y - cposy;
            x1 = dmulscale16(ox, xvect, -oy, yvect) + (xdim << 11);
            y1 = dmulscale16(oy, xvect2, ox, yvect2) + (ydim << 11);

            wal2 = &walls[wal->point2];
            ox = wal2->x - cposx;
            oy = wal2->y - cposy;
            x2 = dmulscale16(ox, xvect, -oy, yvect) + (xdim << 11);
            y2 = dmulscale16(oy, xvect2, ox, yvect2) + (ydim << 11);

            draw_line(x1, y1, x2, y2, col);
        }
    }

    /* Floor-aligned sprites. */
    k = players[screenpeek].i;
    for (i = 0; i < numsectors; i++) {
        if (!(show2dsector[i >> 3] & (1 << (i & 7))))
            continue;
        for (j = headspritesect[i]; j >= 0; j = nextspritesect[j]) {
            spr = &sprites[j];

            if (j == k || (spr->cstat & 0x8000) || spr->cstat == 257 || spr->xrepeat == 0)
                continue;

            col = 71; // cyan
            if (spr->cstat & 1)
                col = 234; // magenta

            sprx = spr->x;
            spry = spr->y;

            if ((spr->cstat & 257) != 0)
                switch (spr->cstat & 48) {
                    case 0:
                        break;
                    case 16:
                        break;
                    case 32:

                        tilenum = spr->picnum;
                        xoff = (long)((signed char)((picanm[tilenum] >> 8) & 255)) +
                               (signed char)spr->xoffset;
                        yoff = (long)((signed char)((picanm[tilenum] >> 16) & 255)) +
                               (signed char)spr->yoffset;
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
                        x1 = sprx + dmulscale16(sinang, dax, cosang, day);
                        y1 = spry + dmulscale16(sinang, day, -cosang, dax);
                        edge_length = xspan * xrepeat;
                        x2 = x1 - mulscale16(sinang, edge_length);
                        y2 = y1 + mulscale16(cosang, edge_length);
                        edge_length = yspan * yrepeat;
                        k = -mulscale16(cosang, edge_length);
                        x3 = x2 + k;
                        x4 = x1 + k;
                        k = -mulscale16(sinang, edge_length);
                        y3 = y2 + k;
                        y4 = y1 + k;

                        ox = x1 - cposx;
                        oy = y1 - cposy;
                        x1 = dmulscale16(ox, xvect, -oy, yvect);
                        y1 = dmulscale16(oy, xvect2, ox, yvect2);

                        ox = x2 - cposx;
                        oy = y2 - cposy;
                        x2 = dmulscale16(ox, xvect, -oy, yvect);
                        y2 = dmulscale16(oy, xvect2, ox, yvect2);

                        ox = x3 - cposx;
                        oy = y3 - cposy;
                        x3 = dmulscale16(ox, xvect, -oy, yvect);
                        y3 = dmulscale16(oy, xvect2, ox, yvect2);

                        ox = x4 - cposx;
                        oy = y4 - cposy;
                        x4 = dmulscale16(ox, xvect, -oy, yvect);
                        y4 = dmulscale16(oy, xvect2, ox, yvect2);

                        draw_line(x1 + (xdim << 11), y1 + (ydim << 11), x2 + (xdim << 11),
                                  y2 + (ydim << 11), col);

                        draw_line(x2 + (xdim << 11), y2 + (ydim << 11), x3 + (xdim << 11),
                                  y3 + (ydim << 11), col);

                        draw_line(x3 + (xdim << 11), y3 + (ydim << 11), x4 + (xdim << 11),
                                  y4 + (ydim << 11), col);

                        draw_line(x4 + (xdim << 11), y4 + (ydim << 11), x1 + (xdim << 11),
                                  y1 + (ydim << 11), col);

                        break;
                }
        }
    }

    /* Solid walls. */
    for (i = 0; i < numsectors; i++) {
        if (!(show2dsector[i >> 3] & (1 << (i & 7))))
            continue;

        startwall = sectors[i].wallptr;
        endwall = sectors[i].wallptr + sectors[i].wallnum;

        k = -1;
        for (j = startwall, wal = &walls[startwall]; j < endwall; j++, wal++) {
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
                ox = wal->x - cposx;
                oy = wal->y - cposy;
                x1 = dmulscale16(ox, xvect, -oy, yvect) + (xdim << 11);
                y1 = dmulscale16(oy, xvect2, ox, yvect2) + (ydim << 11);
            }

            k = wal->point2;
            wal2 = &walls[k];
            ox = wal2->x - cposx;
            oy = wal2->y - cposy;
            x2 = dmulscale16(ox, xvect, -oy, yvect) + (xdim << 11);
            y2 = dmulscale16(oy, xvect2, ox, yvect2) + (ydim << 11);

            draw_line(x1, y1, x2, y2, 24);
        }
    }

    /* Deer additionally draws status-1 markers before the player list.
     * After reading picnum, the original indexes sprite fields by that
     * tile value. Keep the next status index before reusing p. */
    for (p = headspritestat[1]; p >= 0; p = next_marker(nextp)) {
        long rel_x, rel_y, marker_scale;

        nextp = nextspritestat[p];
        rel_x = sprites[p].x - cposx;
        rel_y = sprites[p].y - cposy;
        daang = (sprites[p].ang - cang) & 2047;
        x1 = mulscale(rel_x, xvect, 16) - mulscale(rel_y, yvect, 16);
        y1 = mulscale(rel_y, xvect2, 16) + mulscale(rel_x, yvect2, 16);
        p = sprites[p].picnum;
        marker_scale = mulscale(czoom * (sprites[p].yrepeat + 1), yxaspect, 16);
        if (marker_scale < 22000)
            marker_scale = 22000;
        else if (marker_scale > (65536 << 1))
            marker_scale = (65536 << 1);
        rotate_sprite((x1 << 4) + (xdim << 15), (y1 << 4) + (ydim << 15), marker_scale, daang,
                      p, sprites[p].shade, sprites[p].pal, (sprites[p].cstat & 2) >> 1, view_x1,
                      view_y1, view_x2, view_y2);
    }

    for (p = connecthead; p >= 0; p = connectpoint2[p]) {
        if (scroll_mode && p == screenpeek)
            continue;

        ox = sprites[players[p].i].x - cposx;
        oy = sprites[players[p].i].y - cposy;
        daang = (sprites[players[p].i].ang - cang) & 2047;
        if (p == screenpeek) {
            ox = 0;
            oy = 0;
            daang = 0;
        }
        x1 = mulscale(ox, xvect, 16) - mulscale(oy, yvect, 16);
        y1 = mulscale(oy, xvect2, 16) + mulscale(ox, yvect2, 16);

        if (p == screenpeek || coop == 1) {
            if (players[p].OnMotorcycle)
                i = RRTILE7169;
            else if (players[p].OnBoat)
                i = RRTILE7191;
            else if (sprites[players[p].i].xvel > 16 && players[p].on_ground)
                i = APLAYERTOP + (((long)totalclock >> 4) & 3);
            else
                i = APLAYERTOP;

            j = klabs(players[p].truefz - players[p].posz) >> 8;
            j = mulscale(czoom * (sprites[players[p].i].yrepeat + j), yxaspect, 16);

            if (j < 22000)
                j = 22000;
            else if (j > (65536 << 1))
                j = (65536 << 1);

            if (players[p].OnMotorcycle)
                rotate_sprite((x1 << 4) + (xdim << 15), (y1 << 4) + (ydim << 15), j >> 1, daang,
                              i, sprites[players[p].i].shade, sprites[players[p].i].pal,
                              (sprites[players[p].i].cstat & 2) >> 1, view_x1, view_y1, view_x2,
                              view_y2);
            else if (players[p].OnBoat)
                rotate_sprite((x1 << 4) + (xdim << 15), (y1 << 4) + (ydim << 15), j >> 1, daang,
                              i, sprites[players[p].i].shade, sprites[players[p].i].pal,
                              (sprites[players[p].i].cstat & 2) >> 1, view_x1, view_y1, view_x2,
                              view_y2);
            else
                rotate_sprite((x1 << 4) + (xdim << 15), (y1 << 4) + (ydim << 15), j, daang, i,
                              sprites[players[p].i].shade, sprites[players[p].i].pal,
                              (sprites[players[p].i].cstat & 2) >> 1, view_x1, view_y1, view_x2,
                              view_y2);
        }
    }
}

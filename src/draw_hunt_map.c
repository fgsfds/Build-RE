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

/* Restored from the original Deer RDH.EXE instructions; see docs/RDH.md. */
#include "HUNT.H"

struct wall_record {
    long x, y;
    short point2, nextwall, nextsector, cstat, picnum, overpicnum;
    char shade;
    unsigned char pal, xrepeat, yrepeat, xpanning, ypanning;
    short lotag, hitag, extra;
};
extern struct wall_record walls[8192];

extern long yxaspect, windowx1, windowy1, windowx2, windowy2;
void draw_line(long, long, long, long, unsigned char);
#pragma aux draw_line modify exact [eax ebx ecx edx]
long mulscale16(long,long);
#pragma aux mulscale16 = "imul edx" "shrd eax,edx,16" parm nomemory [eax][edx] value [eax] modify exact [eax edx];
long dmulscale16(long,long,long,long);
#pragma aux dmulscale16 = "imul edx" "mov ebx,eax" "mov eax,esi" "mov esi,edx" "imul edi" "add eax,ebx" "adc edx,esi" "shrd eax,edx,16" parm nomemory [eax][edx][esi][edi] value [eax] modify exact [eax ebx edx esi];

void draw_hunt_map(long playerx, long playery, long zoom, short angle)
{
    long i, xvect, yvect, yvect2, xvect2, xdim, ydim;
    long xorigin, yorigin;
    long x1, y1, x2, y2;
    long ox, oy;
    long j, k, startwall, endwall;

    if (!map_enabled)
        return;

    xvect = sintable[(-angle) & 2047] * zoom;
    yvect = sintable[(1536 - angle) & 2047] * zoom;
    xvect2 = mulscale16(xvect, yxaspect);
    yvect2 = mulscale16(yvect, yxaspect);
    xdim = windowx2 - windowx1;
    ydim = windowy2 - windowy1;
    xorigin = 0;
    yorigin = 0;

    /* Reuse the last endpoint when consecutive visible walls share a vertex. */
    {
        struct wall_record *wal, *wal2;
        for (i = 0; i < numsectors; i++) {
            startwall = sectors[i].wallptr;
            endwall = startwall + sectors[i].wallnum;
            k = -1;
            for (j = startwall, wal = &walls[startwall]; j < endwall; j++, wal++) {
                if (wal->nextwall >= 0)
                    continue;
                if (!(map_walls[j >> 3] & (1 << (j & 7))))
                    continue;
                if (!tile_width[wal->picnum] || !tile_height[wal->picnum])
                    continue;
                if (j == k) {
                    x1 = x2;
                    y1 = y2;
                } else {
                    ox = wal->x;
                    oy = wal->y;
                    x1 = dmulscale16(ox, xvect, -oy, yvect) + (xdim << 11);
                    y1 = dmulscale16(oy, xvect2, ox, yvect2) + (ydim << 11);
                }
                k = wal->point2;
                wal2 = &walls[k];
                ox = wal2->x;
                oy = wal2->y;
                x2 = dmulscale16(ox, xvect, -oy, yvect) + (xdim << 11);
                y2 = dmulscale16(oy, xvect2, ox, yvect2) + (ydim << 11);
                draw_line(x1, y1, x2, y2, 74);
            }
        }
    }

    /* For markers, x1 and x2 hold the projected X and Y of one point. */
    {
        long tile, found;
        for (i = 0; i < 4096; i++) {
            tile = 0;
            found = 0;
            switch (sprites[i].picnum) {
                case 5635:
                    tile = 5665;
                    found = 1;
                    break;
                case 4945:
                    tile = 4966;
                    found = 1;
                    break;
                case 4260:
                    tile = 4311;
                    found = 1;
                    break;
                case 6658:
                    tile = 6777;
                    found = 1;
                    break;
            }
            if (found) {
                long center_y = ydim << 15;
                ox = sprites[i].x - xorigin;
                oy = sprites[i].y - yorigin;
                x1 = dmulscale16(ox, xvect, -oy, yvect);
                x2 = dmulscale16(oy, xvect2, ox, yvect2);
                rotate_sprite((xdim << 15) + (x1 << 4), (x2 << 4) + center_y, 0x2000, 0, tile,
                              0, 0, 0, windowx1, windowy1, windowx2, windowy2);
            }
        }
    }

    /* The player marker rotates with the viewed player. */
    {
        ox = playerx - xorigin;
        oy = playery - yorigin;
        x1 = dmulscale16(ox, xvect, -oy, yvect);
        x2 = dmulscale16(oy, xvect2, ox, yvect2);
        rotate_sprite((x1 << 4) + (xdim << 15), (x2 << 4) + (ydim << 15), 0x10000,
                      (players[screenpeek].ang + 512) & 2047, 7060, 0, 0, 0, windowx1, windowy1,
                      windowx2, windowy2);
    }
}

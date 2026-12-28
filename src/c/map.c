// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
/*
Copyright (C) 2010-2019 EDuke32 developers and contributors
Copyright (C) 2019 sirlemonhead, Nuke.YKT

This file is part of PCExhumed.

PCExhumed is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License version 2
as published by the Free Software Foundation.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301, USA.
*/
/* Overhead map adapted from Build GAME.C and PCExhumed map.cpp.
 * See docs/HISTORICAL-PORT-REVIEW.md for the source revisions. */
#include "build95.h"
#include "buildaux.h"
#include "player.h"

extern signed char show2dsector[128];
extern signed char show2dwall[1024];
extern signed char show2dsprite[512];
int ldMapZoom;
int lMapZoom;
extern short numsectors;
extern short initsect;
extern int nLocalPlayer;
extern short nPlayerTorch[];
extern short nFreeze;
extern int initx;
extern int inity;
extern short inita;

extern short sintable[];
extern long xdim, ydim, yxaspect;
extern short tilesizx[], tilesizy[];
#ifdef RELEASE_SEPT
extern short headspritesect[], nextspritesect[];
#define MAP_MARKER_COLOR 152
#else
extern short headspritestat[], nextspritestat[];
short bShowTowers = 0;
#define MAP_MARKER_COLOR 170
#endif
extern void drawline256(long x1, long y1, long x2, long y2, int col);

/* The DOS map uses a variable shift for each product. The original
 * call contract reloads the argument registers between products. */
extern long mulscale(long a, long b, long shift);
#pragma aux mulscale = \
    "imul ebx" \
    "shrd eax, edx, cl" \
    parm nomemory [eax] [ebx] [ecx] value [eax] modify [edx]

void InitMap(void) {
    int i;
    for (i = 0; i < (int)sizeof(show2dsector); i++) show2dsector[i] = 0;
    for (i = 0; i < (int)sizeof(show2dwall); i++) show2dwall[i] = 0;
    for (i = 0; i < (int)sizeof(show2dsprite); i++) show2dsprite[i] = 0;
    lMapZoom = 1000;
    ldMapZoom = 64;
}

void MarkSectorSeen(int nSector);

void GrabMap(void) {
    int i;
    for (i = 0; i < numsectors; i++) {
        MarkSectorSeen(i);
    }
}

/* GrabMap passes a promoted int. Only its low word indexes the map. */
void MarkSectorSeen(s)
short s;
{
    if (!(show2dsector[s >> 3] & (1 << (s & 7)))) {
        int start;
        int w;
        int endw;
        show2dsector[s >> 3] |= (unsigned char)(1 << (s & 7));
        start = sector[s].wallptr;
        endw = sector[s].wallptr + sector[s].wallnum;
        for (w = start; w < endw; w++) {
            show2dwall[w >> 3] |= (unsigned char)(1 << (w & 7));
        }
    }
}

void drawoverheadmap(long cposx, long cposy, long czoom, short cang) {
    long i, j, k, x1, y1, x2, y2, ox, oy;
    long z1, z2, startwall, endwall;
    long xvect, yvect, xvect2, yvect2;
    walltype *wal, *wal2;
    short col;
    long nPlayerZ;

    xvect = sintable[(2048 - cang) & 2047] * czoom;
    yvect = sintable[(1536 - cang) & 2047] * czoom;
    xvect2 = mulscale(xvect, yxaspect, 16);
    yvect2 = mulscale(yvect, yxaspect, 16);

    drawline256(xdim << 11, (ydim << 11) - 20480, xdim << 11, (ydim << 11) + 20480, 24);
    drawline256((xdim << 11) - 20480, ydim << 11, xdim << 11, (ydim << 11) - 20480, 24);
    drawline256((xdim << 11) + 20480, ydim << 11, xdim << 11, (ydim << 11) - 20480, 24);

    nPlayerZ = sprite[PlayerList[nLocalPlayer].nSprite].z;

    /* Two-sided walls. */
    for (i = 0; i < numsectors; i++) {
        startwall = sector[i].wallptr;
        endwall = sector[i].wallptr + sector[i].wallnum - 1;
        z1 = sector[i].ceilingz;
        z2 = sector[i].floorz;
        col = klabs(z2 - nPlayerZ) >> 13;
#ifdef RELEASE_SEPT
        if ((long)col > 15) continue;
#else
        if ((long)col > 12) col = 12;
#endif
        col = 111 - col;

        for (j = startwall, wal = &wall[startwall]; j <= endwall; j++, wal++) {
            k = wal->nextwall;
            if (k < 0) continue;
            if ((show2dwall[j >> 3] & (1 << (j & 7))) == 0) continue;
            if (k > j && (show2dwall[k >> 3] & (1 << (k & 7))) > 0) continue;

            if (sector[wal->nextsector].ceilingz == z1 &&
                sector[wal->nextsector].floorz == z2 &&
                ((wal->cstat | wall[wal->nextwall].cstat) & (16 + 32)) == 0) continue;

            ox = wal->x - cposx;
            oy = wal->y - cposy;
            x1 = mulscale(ox, xvect, 16) - mulscale(oy, yvect, 16);
            y1 = mulscale(oy, xvect2, 16) + mulscale(ox, yvect2, 16);

            wal2 = &wall[wal->point2];
            ox = wal2->x - cposx;
            oy = wal2->y - cposy;
            x2 = mulscale(ox, xvect, 16) - mulscale(oy, yvect, 16);
            y2 = mulscale(oy, xvect2, 16) + mulscale(ox, yvect2, 16);

            drawline256(x1 + (xdim << 11), y1 + (ydim << 11),
                        x2 + (xdim << 11), y2 + (ydim << 11), col);
        }
    }

    /* One-sided walls and sprite markers. */
    for (i = 0; i < numsectors; i++) {
        startwall = sector[i].wallptr;
        endwall = sector[i].wallptr + sector[i].wallnum - 1;
        col = klabs(sector[i].floorz - nPlayerZ) >> 13;
        if ((long)col > 15) continue;
        col = 111 - col;

        for (j = startwall, wal = &wall[startwall]; j <= endwall; j++, wal++) {
            if (wal->nextwall >= 0) continue;
            if ((show2dwall[j >> 3] & (1 << (j & 7))) == 0) continue;
            if (tilesizx[wal->picnum] == 0 || tilesizy[wal->picnum] == 0) continue;

            ox = wal->x - cposx;
            oy = wal->y - cposy;
            x1 = mulscale(ox, xvect, 16) - mulscale(oy, yvect, 16);
            y1 = mulscale(oy, xvect2, 16) + mulscale(ox, yvect2, 16);

            wal2 = &wall[wal->point2];
            ox = wal2->x - cposx;
            oy = wal2->y - cposy;
            x2 = mulscale(ox, xvect, 16) - mulscale(oy, yvect, 16);
            y2 = mulscale(oy, xvect2, 16) + mulscale(ox, yvect2, 16);

            drawline256(x1 + (xdim << 11), y1 + (ydim << 11),
                        x2 + (xdim << 11), y2 + (ydim << 11), col);
        }

        /* Both versions draw markers inside the visible sector loop. */
#ifdef RELEASE_SEPT
        for (k = headspritesect[i]; k != -1; k = nextspritesect[k]) {
            if ((int)sprite[k].statnum == 120) {
#else
        if (bShowTowers) {
            for (k = headspritestat[406]; k != -1; k = nextspritestat[k]) {
#endif
                ox = sprite[k].x - cposx;
                oy = sprite[k].y - cposy;
                x1 = mulscale(ox, xvect, 16) - mulscale(oy, yvect, 16);
                y1 = mulscale(oy, xvect2, 16) + mulscale(ox, yvect2, 16);

                drawline256(x1 - 2048 + (xdim << 11), y1 - 2048 + (ydim << 11),
                            x1 - 2048 + (xdim << 11), y1 + 2048 + (ydim << 11), MAP_MARKER_COLOR);
                drawline256(x1 + (xdim << 11), y1 - 2048 + (ydim << 11),
                            x1 + (xdim << 11), y1 + 2048 + (ydim << 11), MAP_MARKER_COLOR);
                drawline256(x1 + 2048 + (xdim << 11), y1 - 2048 + (ydim << 11),
                            x1 + 2048 + (xdim << 11), y1 + 2048 + (ydim << 11), MAP_MARKER_COLOR);
            }
        }
    }
}

void UpdateMap(void) {
    if ((int)(signed char)sector[initsect].ceilingpal != 3 || nPlayerTorch[nLocalPlayer] != 0) {
        MarkSectorSeen(initsect);
    }
}

void DrawMap(void) {
    if (!nFreeze) {
        long x = initx, y = inity;
        int ang = inita;
        drawoverheadmap(x, y, lMapZoom, ang);
    }
}

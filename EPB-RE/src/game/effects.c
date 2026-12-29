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

/* Camera, glass and input functions from GAME.C. EGS takes
 * nine stacked arguments. Watcom evaluates them from right to left,
 * then prepares the registers. The order of krand calls is observable. */
#include "actors.h"
#include "actabs.h"
#include "actsign.h"

#define CAMCORNER 2482
#define CAMLIGHT 2484
#define STATIC 351
#define GLASSPIECES 1031

extern volatile long totalclock;
extern long windowx1, windowx2, windowy1, windowy2;
extern void updatesector(long, long, short *);

/* The camera passes the full flags expression as an int. */
extern void rotatesprite(long, long, long, short, short, signed char, unsigned char, int, long,
                         long, long, long);
extern void CONTROL_DefineFlag(int, int);
extern int printf(const char *, ...);

/* World coordinates wrap in the little-endian, flat 32-bit DOS image. */
#define DELTA(a, b) ((long)((a) - (unsigned long)(b)))

/* A sector result of -1 in lotsofcolourglass still reads the two
 * 32-bit heights one record before sector[0]. Use flat addresses so
 * all C array subscripts stay in range. */
#define PLANE(id, member)                                                                          \
    (*(const long *)((unsigned long)&sector[0].member + (unsigned long)(id) * sizeof(sectortype)))
#define WALL_HEIGHT(id)                                                                            \
    DELTA(PLANE(id, floorz), krand() & klabs(DELTA(PLANE(id, ceilingz), PLANE(id, floorz))))

void cameratext(short i)
{
    char flipbits;
    long x, y;

    if (!hittype[i].temp_data[0]) {
        rotatesprite(24 << 16, 33 << 16, 65536L, 0, CAMCORNER, 0, 0, 2, windowx1, windowy1,
                     windowx2, windowy2);
        rotatesprite(294 << 16, 34 << 16, 65536L, 0, CAMCORNER + 1, 0, 0, 2, windowx1, windowy1,
                     windowx2, windowy2);
        rotatesprite(22 << 16, 163 << 16, 65536L, 512, CAMCORNER + 1, 0, 0, 6, windowx1, windowy1,
                     windowx2, windowy2);
        rotatesprite(300 << 16, 163 << 16, 65536L, 512, CAMCORNER + 1, 0, 0, 2, windowx1, windowy1,
                     windowx2, windowy2);
        if (totalclock & 16)
            rotatesprite(46 << 16, 32 << 16, 65536L, 0, CAMLIGHT, 0, 0, 2, windowx1, windowy1,
                         windowx2, windowy2);
    } else {
        flipbits = ((unsigned long)totalclock << 1) & 48;
        for (x = 0; x < 394; x += 64)
            for (y = 0; y < 200; y += 64)
                rotatesprite(x << 16, y << 16, 65536L, 0, STATIC, 0, 0, 2 + flipbits, windowx1,
                             windowy1, windowx2, windowy2);
    }
}

/* Supply live sprites and nonnegative shard counts. vglass requires
 * a valid wall. For a two-sided wall, n and the height step must be
 * positive and the final step must fit in a signed coordinate. */
void vglass(long x, long y, short angle, short wallnum, short n)
{
    long z, step;
    short sect;

    sect = wall[wallnum].nextsector;
    if (sect == -1)
        return;
    step = DELTA(sector[sect].floorz, sector[sect].ceilingz) / n;

    for (z = sector[sect].ceilingz; z < sector[sect].floorz; z += (unsigned long)step)
        EGS(sect, x, y, DELTA(z, krand() & 8191), GLASSPIECES + (z & (krand() % 3)), -32, 36, 36,
            angle + 128 - (krand() & 255), 16 + (krand() & 31), 0, -1, 5);
}

/* Negative wall numbers emit shards around the sprite. For an edge,
 * offset the start one world unit to the side before subdividing it. */
void lotsofglass(short i, short wallnum, short n)
{
    long j, dx, dy, z, x, y;
    short sect, angle;

    sect = -1;

    if (wallnum < 0) {
        for (j = n - 1; j >= 0; j--) {
            angle = sprite[i].ang - 256 + (krand() & 511) + 1024;
            EGS(sprite[i].sectnum, sprite[i].x, sprite[i].y, sprite[i].z, GLASSPIECES + (j % 3),
                -32, 36, 36, angle, 32 + (krand() & 63), 1024 - (krand() & 1023), i, 5);
        }
        return;
    }

    j = n + 1;

    x = wall[wallnum].x;
    y = wall[wallnum].y;

    dx = DELTA(wall[wall[wallnum].point2].x, x);
    dy = DELTA(wall[wall[wallnum].point2].y, y);

    x -= (unsigned long)ksgn(dy);
    y += (unsigned long)ksgn(dx);

    dx /= j;
    dy /= j;

    for (j = n; j > 0; j--) {
        x += (unsigned long)dx;
        y += (unsigned long)dy;

        updatesector(x, y, &sect);
        if (sect >= 0) {
            z = WALL_HEIGHT(sect);
            if (z < -(32 << 8) || z > (32 << 8))
                z = sprite[i].z - (32ul << 8) + (krand() & ((64 << 8) - 1));
            angle = sprite[i].ang - 1024;
            EGS(sprite[i].sectnum, x, y, z, GLASSPIECES + (j % 3), -32, 36, 36, angle,
                32 + (krand() & 63), -(krand() & 1023), i, 5);
        }
    }
}

/* EGS returns a live sprite index on the palette-copy paths. */
void spriteglass(short i, short n)
{
    long j, shard, angle, z;

    for (j = n; j > 0; j--) {
        angle = krand() & 2047;
        z = sprite[i].z - (unsigned long)((krand() & 16) << 8);
        shard =
            EGS(sprite[i].sectnum, sprite[i].x, sprite[i].y, z, GLASSPIECES + (j % 3), krand() & 15,
                36, 36, angle, 32 + (krand() & 63), -512 - (krand() & 2047), i, 5);
        sprite[shard].pal = sprite[i].pal;
    }
}

/* Walk consecutive vertices, leaving the closing edge untouched. */
void ceilingglass(short i, short sectnum, short n)
{
    long j, dx, dy, z, x, y;
    short angle, edge, startwall, endwall;

    startwall = sector[sectnum].wallptr;
    endwall = startwall + sector[sectnum].wallnum;

    for (edge = startwall; edge < (endwall - 1); edge++) {
        x = wall[edge].x;
        y = wall[edge].y;

        dx = DELTA(wall[edge + 1].x, x) / (n + 1);
        dy = DELTA(wall[edge + 1].y, y) / (n + 1);

        for (j = n; j > 0; j--) {
            x += (unsigned long)dx;
            y += (unsigned long)dy;
            angle = krand() & 2047;
            z = sector[sectnum].ceilingz + (unsigned long)((krand() & 15) << 8);
            EGS(sectnum, x, y, z, GLASSPIECES + (j % 3), -32, 36, 36, angle, (krand() & 31), 0, i,
                5);
        }
    }
}

/* Coloured wall shards use the original endpoints and still spawn
 * when updatesector returns -1. */
void lotsofcolourglass(short i, short wallnum, short n)
{
    long j, dx, dy, z, x, y;
    short sect = -1, angle, shard;

    if (wallnum < 0) {
        for (j = n - 1; j >= 0; j--) {
            angle = krand() & 2047;
            shard = EGS(sprite[i].sectnum, sprite[i].x, sprite[i].y,
                        sprite[i].z - (unsigned long)(krand() & (63 << 8)), GLASSPIECES + (j % 3),
                        -32, 36, 36, angle, 32 + (krand() & 63), 1024 - (krand() & 2047), i, 5);
            sprite[shard].pal = krand() & 15;
        }
        return;
    }

    j = n + 1;
    x = wall[wallnum].x;
    y = wall[wallnum].y;

    dx = DELTA(wall[wall[wallnum].point2].x, wall[wallnum].x) / j;
    dy = DELTA(wall[wall[wallnum].point2].y, wall[wallnum].y) / j;

    for (j = n; j > 0; j--) {
        x += (unsigned long)dx;
        y += (unsigned long)dy;

        updatesector(x, y, &sect);
        z = WALL_HEIGHT(sect);
        if (z < -(32 << 8) || z > (32 << 8))
            z = sprite[i].z - (32ul << 8) + (krand() & ((64 << 8) - 1));
        angle = sprite[i].ang - 1024;
        shard = EGS(sprite[i].sectnum, x, y, z, GLASSPIECES + (j % 3), -32, 36, 36, angle,
                    32 + (krand() & 63), -(krand() & 2047), i, 5);
        sprite[shard].pal = krand() & 7;
    }
}

/* EPB registers 52 consecutive game functions as non-toggle buttons.
 * Keep the original direct calls in order. */
#define FOUR_BUTTONS(first)                                                                        \
    do {                                                                                           \
        CONTROL_DefineFlag(first, 0);                                                              \
        CONTROL_DefineFlag(first + 1, 0);                                                          \
        CONTROL_DefineFlag(first + 2, 0);                                                          \
        CONTROL_DefineFlag(first + 3, 0);                                                          \
    } while (0)

void SetupGameButtons(void)
{
    FOUR_BUTTONS(0);
    FOUR_BUTTONS(4);
    FOUR_BUTTONS(8);
    FOUR_BUTTONS(12);
    FOUR_BUTTONS(16);
    FOUR_BUTTONS(20);
    FOUR_BUTTONS(24);
    FOUR_BUTTONS(28);
    FOUR_BUTTONS(32);
    FOUR_BUTTONS(36);
    FOUR_BUTTONS(40);
    FOUR_BUTTONS(44);
    FOUR_BUTTONS(48);
}

long GetTime(void)
{
    return totalclock;
}

/* The five calibration messages are existing strings in object 3. */
extern char joystick_center[], joystick_upper_left[], joystick_lower_right[];
extern char throttle_center[], rudder_center[];

void CenterCenter(void)
{
    printf(joystick_center);
}

void UpperLeft(void)
{
    printf(joystick_upper_left);
}

void LowerRight(void)
{
    printf(joystick_lower_right);
}

void CenterThrottle(void)
{
    printf(throttle_center);
}

void CenterRudder(void)
{
    printf(rudder_center);
}

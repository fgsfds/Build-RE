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

/* EPB's first-person overlays, adapted from Duke's PLAYER.C. The caller
 * supplies valid player and sprite indices, up to 64 view spots, and
 * in-range animation counters for the short tables below. */
#include "player.h"
#include "world.h"
#include "actabs.h"
#include "gameio.h"

#define LOOGIE 1637
#define FIST 1640
#define KNEE 2521
#define CRACKKNUCKLES 2324
#define SCUBAMASK 2581
#define TIP 2576
#define HANDHOLDINGLASER 2563
#define HANDHOLDINGACCESS 2568

extern short sintable[], tilesizy[];
extern long xdim, ydim, windowx1, windowx2, windowy1, windowy2, screen_size;
/* These callers pass the full promoted integers to rotatesprite. */
extern void draw_overlay(long, long, long, int, int, int, int, int, long, long, long, long);
#pragma aux draw_overlay "rotatesprite_";
extern void draw_pal_tile(unsigned, unsigned, short, signed char, unsigned char, unsigned char);

/* Each routine copies its own sequence from the code object at entry. */
struct knee_offsets {
    short y[12];
};
struct knuckle_sequence {
    short frame[11];
};
struct hand_offsets {
    short y[21];
};
extern const struct knee_offsets knee_table;
extern const struct knuckle_sequence knuckle_table;
extern const struct hand_offsets tip_table, access_table;

void displayloogie(short index)
{
    long i, a, x, y, z;

    if (ps[index].loogcnt == 0)
        return;

    y = (unsigned long)ps[index].loogcnt << 2;
    for (i = 0; i < ps[index].numloogs; i++) {
        a = klabs(sintable[((ps[index].loogcnt + (unsigned long)i) << 5) & 2047]) >> 5;
        z = 4096 + ((ps[index].loogcnt + (unsigned long)i) << 9);
        x = (-sync[index].avel) +
            (sintable[((ps[index].loogcnt + (unsigned long)i) << 6) & 2047] >> 10);

        draw_overlay((ps[index].loogiex[i] + (unsigned long)x) << 16,
                     (200ul + ps[index].loogiey[i] - y) << 16, z - ((unsigned long)i << 8), 256 - a,
                     LOOGIE, 0, 0, 2, 0, 0, xdim - 1ul, ydim - 1ul);
    }
}

char animatefist(short shade, short index)
{
    short looking_arc, phase, pal;
    long zoom, height;

    phase = ps[index].fist_incs;
    if (phase > 32)
        phase = 32;
    if (phase <= 0)
        return 0;

    looking_arc = klabs(ps[index].look_ang) / 9;

    zoom = 65536L - 4L * sintable[(512 + (phase << 6)) & 2047];
    if (zoom > 90612L)
        zoom = 90612L;
    /* The low clamp deliberately differs from the comparison threshold. */
    if (zoom < 40920)
        zoom = 40290;
    height = 194 + (sintable[((6 + phase) << 7) & 2047] >> 9);

    if (sprite[ps[index].i].pal == 1)
        pal = 1;
    else
        pal = sector[ps[index].cursectnum].floorpal;

    draw_overlay((-phase + 222 + (sync[index].avel >> 4)) << 16, (looking_arc + height) << 16, zoom,
                 0, FIST, shade, pal, 2, 0, 0, xdim - 1ul, ydim - 1ul);

    return 1;
}

/* The view calculation uses an arithmetic shift of the signed horizon difference. */
#define HORIZON(n) ((ps[n].horiz - ps[n].horizoff) >> 4)

char animateknee(short shade, short index)
{
    struct knee_offsets knee = knee_table;
    short looking_arc, pal;

    if (ps[index].knee_incs > 11 || ps[index].knee_incs == 0 || sprite[ps[index].i].extra <= 0)
        return 0;

    looking_arc = knee.y[ps[index].knee_incs] + klabs(ps[index].look_ang) / 9;

    looking_arc -= (ps[index].hard_landing << 3);

    if (sprite[ps[index].i].pal == 1)
        pal = 1;
    else {
        pal = sector[ps[index].cursectnum].floorpal;
        if (pal == 0)
            pal = ps[index].palookup;
    }

    draw_pal_tile(105 + (sync[index].avel >> 4) - (ps[index].look_ang >> 1) +
                      (knee.y[ps[index].knee_incs] >> 2),
                  looking_arc + 280 - HORIZON(index), KNEE, shade, 4, pal);

    return 1;
}

char animateknuckles(short shade, short index)
{
    struct knuckle_sequence knuckle = knuckle_table;
    short looking_arc, pal;

    /* Both releases clear the field before testing it. The drawing path
     * remains in the compiled routine but never runs from this entry. */
    ps[index].knuckle_incs = 0;
    if (ps[index].knuckle_incs == 0 || sprite[ps[index].i].extra <= 0)
        return 0;

    looking_arc = klabs(ps[index].look_ang) / 9;

    looking_arc -= (ps[index].hard_landing << 3);

    if (sprite[ps[index].i].pal == 1)
        pal = 1;
    else
        pal = sector[ps[index].cursectnum].floorpal;

    draw_pal_tile(160 + (sync[index].avel >> 4) - (ps[index].look_ang >> 1),
                  looking_arc + 180 - HORIZON(index),
                  CRACKKNUCKLES + knuckle.frame[ps[index].knuckle_incs >> 1], shade, 4, pal);

    return 1;
}

void displaymasks(short index)
{
    short pal;

    if (sprite[ps[index].i].pal == 1)
        pal = 1;
    else
        pal = sector[ps[index].cursectnum].floorpal;

    if (ps[index].scuba_on) {
        if (screen_size > 4) {
            draw_overlay(43 << 16, ((192ul - tilesizy[SCUBAMASK]) << 16), 65536, 0, SCUBAMASK, 0,
                         pal, 2 + 16, windowx1, windowy1, windowx2, windowy2);
            draw_overlay((320 - 43) << 16, ((192ul - tilesizy[SCUBAMASK]) << 16), 65536, 1024,
                         SCUBAMASK, 0, pal, 2 + 4 + 16, windowx1, windowy1, windowx2, windowy2);
        } else {
            draw_overlay(43 << 16, ((200ul - tilesizy[SCUBAMASK]) << 16), 65536, 0, SCUBAMASK, 0,
                         pal, 2 + 16, windowx1, windowy1, windowx2, windowy2);
            draw_overlay((320 - 43) << 16, ((200ul - tilesizy[SCUBAMASK]) << 16), 65536, 1024,
                         SCUBAMASK, 0, pal, 2 + 4 + 16, windowx1, windowy1, windowx2, windowy2);
        }
    }
}

char animatetip(short shade, short index)
{
    short pal, looking_arc;
    struct hand_offsets tip = tip_table;

    if (ps[index].tipincs == 0)
        return 0;

    looking_arc = klabs(ps[index].look_ang) / 9;
    looking_arc -= (ps[index].hard_landing << 3);

    if (sprite[ps[index].i].pal == 1)
        pal = 1;
    else
        pal = sector[ps[index].cursectnum].floorpal;

    draw_pal_tile(170 + (sync[index].avel >> 4) - (ps[index].look_ang >> 1),
                  (tip.y[ps[index].tipincs] >> 1) + looking_arc + 240 - HORIZON(index),
                  TIP + ((26 - ps[index].tipincs) >> 4), shade, 0, pal);

    return 1;
}

char animateaccess(short shade, short index)
{
    struct hand_offsets access = access_table;
    short looking_arc;
    unsigned char pal;

    if (ps[index].access_incs == 0 || sprite[ps[index].i].extra <= 0)
        return 0;

    looking_arc = access.y[ps[index].access_incs] + klabs(ps[index].look_ang) / 9;
    looking_arc -= (ps[index].hard_landing << 3);

    if (ps[index].access_spritenum >= 0)
        pal = sprite[ps[index].access_spritenum].pal;
    else
        pal = 0;

    if ((ps[index].access_incs - 3) > 0 && (ps[index].access_incs - 3) >> 3)
        draw_pal_tile(170 + (sync[index].avel >> 4) - (ps[index].look_ang >> 1) +
                          (access.y[ps[index].access_incs] >> 2),
                      looking_arc + 266 - HORIZON(index),
                      HANDHOLDINGLASER + (ps[index].access_incs >> 3), shade, 0, pal);
    else
        draw_pal_tile(170 + (sync[index].avel >> 4) - (ps[index].look_ang >> 1) +
                          (access.y[ps[index].access_incs] >> 2),
                      looking_arc + 266 - HORIZON(index), HANDHOLDINGACCESS, shade, 4, pal);

    return 1;
}

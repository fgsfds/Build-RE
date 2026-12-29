/*
 * Adapted from weapon_amounts and patchstatusbar in
 * NBlood/Redneck-Rampage-RE game2.c (revision linked below).
 * Copyright (C) 1996, 2003 - 3D Realms Entertainment
 * Copyright (C) 2017-2019 Nuke.YKT
 * Original source: 1996 - Todd Replogle.
 * Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms.
 *
 * This file is free software under the GNU General Public License,
 * version 2 or (at your option) any later version.
 * Distributed without any warranty, including MERCHANTABILITY or FITNESS
 * FOR A PARTICULAR PURPOSE. See ../audio/COPYING for the license.
 *
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/fe4012ed8b49d6a2aa78cbca20b6722fd9ba2a97/game2.c
 */

#include "hudabi.h"

/* This view covers slots through 19, the highest used here.
 * The subweapon selector is a signed word in both releases. */
typedef struct {
    unsigned char prefix[676];
    short subweapon;
    short ammo[20];
    unsigned char gap[68];
    short current;
    unsigned char tail[191];
    unsigned char owned[20];
    unsigned char rest[15];
} AmmoPlayer;

typedef char CheckPlayerSize[sizeof(AmmoPlayer) == 1014 ? 1 : -1];
extern long max_ammo[];

/* Build scale uses a signed 64-bit intermediate in EDX:EAX.
 * The four calls scale edges from the 320 by 200 coordinate space. */
extern long scale(long, long, long);
#pragma aux scale = "imul edx" "idiv ecx" parm nomemory [eax] [edx] [ecx] modify exact [eax edx];

#define PATCH_PANEL(x1, y1, x2, y2) \
    draw_hud_sprite(0, 166L << 16, 65536, 0, 2462, 4, 0, 218, \
                    scale(x1, xdim, 320), scale(y1, ydim, 200), \
                    scale(x2, xdim, 320) - 1, scale(y2, ydim, 200) - 1)

#ifdef GAME_UPDATE
enum {
    LEFT_MIDDLE = 5, CENTER_TOP = 4, CENTER_MIDDLE = 3, CENTER_BOTTOM = 14,
    RIGHT_TOP = 15, RIGHT_MIDDLE = 16, RIGHT_BOTTOM = 17, ALTERNATE = 19
};
#define EARLY_SLOT(bit) 1
#else
enum {
    LEFT_MIDDLE = 4, CENTER_TOP = 3, CENTER_MIDDLE = 2, CENTER_BOTTOM = 11,
    RIGHT_TOP = 12, RIGHT_MIDDLE = 13, RIGHT_BOTTOM = 14, ALTERNATE = 16
};
#define EARLY_SLOT(bit) (mask & (bit))
#endif

#define TOTALS(i) p->ammo[i], max_ammo[i]
#define SHADE(i, strength) ((!p->owned[i]) * 9 + 12 - (strength) * (current == (i)))

void draw_weapon_amounts(const AmmoPlayer *p, unsigned x, unsigned y, unsigned mask)
{
    int current = p->current;
    enum { REMOTE = CENTER_MIDDLE };

#ifdef GAME_UPDATE
    /* The update redraws the left and center columns even with a clear
     * mask. The first four counters use the same screen position. */
    draw_weapon_triple(7, x, y, TOTALS(7), 12 - 20 * (current == 7));
    draw_weapon_triple(8, x, y, TOTALS(8), 12 - 20 * (current == 8));
    draw_weapon_triple(2, x, y, TOTALS(2), 12 - 20 * (current == 2));
    draw_weapon_triple(6, x, y, TOTALS(6), 12 - 20 * (current == 6));
#else
    if (mask & 4) {
        if (mask != ~0U)
            PATCH_PANEL(96, 178, 108, 184);
        draw_weapon_triple(5, x, y, TOTALS(5), 12 - 20 * (current == 5));
    }
#endif
    if (EARLY_SLOT(8)) {
        if (mask != ~0U)
            PATCH_PANEL(96, 184, 108, 190);
        draw_weapon_triple(LEFT_MIDDLE, x, y + 6,
                           TOTALS(LEFT_MIDDLE), SHADE(LEFT_MIDDLE, 18));
    }
    if (EARLY_SLOT(16)) {
        if (mask != ~0U)
            PATCH_PANEL(96, 190, 108, 196);
        draw_weapon_triple(1, x, y + 12, TOTALS(1), SHADE(1, 18));
    }
    if (EARLY_SLOT(32)) {
        if (mask != ~0U)
            PATCH_PANEL(135, 178, 143, 184);
        draw_weapon_pair(CENTER_TOP, x + 39, y,
                         TOTALS(CENTER_TOP), SHADE(CENTER_TOP, 19));
    }
    if (EARLY_SLOT(64)) {
        if (mask != ~0U)
            PATCH_PANEL(135, 184, 143, 190);
        /* The upstream weapon and remote checks both compare against
         * the same slot here. Both comparisons are present in EPB. */
        draw_weapon_pair(CENTER_MIDDLE, x + 39, y + 6, TOTALS(CENTER_MIDDLE),
                         ((!p->ammo[CENTER_MIDDLE]) | (!p->owned[CENTER_MIDDLE])) * 9 + 12 -
                         19 * ((current == CENTER_MIDDLE) || (current == REMOTE)));
    }
    if (EARLY_SLOT(128)) {
        if (mask != ~0U)
            PATCH_PANEL(135, 190, 143, 196);
        /* Both selected bits lie above bit 15. Preserve the signed
         * promotion that makes this a test of the sign bit. */
        if (p->subweapon & (1 << ALTERNATE))
            draw_weapon_pair(CENTER_BOTTOM, x + 39, y + 12,
                             TOTALS(ALTERNATE), SHADE(ALTERNATE, 18));
        else
            draw_weapon_pair(CENTER_BOTTOM, x + 39, y + 12,
                             TOTALS(CENTER_BOTTOM), SHADE(CENTER_BOTTOM, 18));
    }
    if (mask & 256) {
        if (mask != ~0U)
            PATCH_PANEL(166, 178, 174, 184);
        draw_weapon_pair(RIGHT_TOP, x + 70, y,
                         TOTALS(RIGHT_TOP), SHADE(RIGHT_TOP, 18));
    }
    if (mask & 512) {
        if (mask != ~0U)
            PATCH_PANEL(166, 184, 174, 190);
        draw_weapon_pair(RIGHT_MIDDLE, x + 70, y + 6,
                         TOTALS(RIGHT_MIDDLE), SHADE(RIGHT_MIDDLE, 18));
    }
    if (mask & 65536) {
        if (mask != ~0U)
            PATCH_PANEL(166, 190, 174, 196);
        draw_weapon_pair(-1, x + 70, y + 12,
                         TOTALS(RIGHT_BOTTOM), SHADE(RIGHT_BOTTOM, 18));
    }
}

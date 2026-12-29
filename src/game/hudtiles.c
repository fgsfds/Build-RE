/*
 * Palette helper adapted from Deer-RE src/myospal.c at
 * c821a7025d9b2ed40f6015ef0776bfece1e9e259 (NBlood/Redneck-Rampage-RE game2.c).
 * Weapon counters adapted from game2.c at
 * fe4012ed8b49d6a2aa78cbca20b6722fd9ba2a97 in the same upstream project.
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

#include "tileabi.h"

/* Watcom passes promoted 32-bit tile and shade slots. The renderer
 * consumes the low word and low byte. Inventory shades are unsigned
 * here, while both single-tile callers sign-extend their shades. */
extern void draw_hud_sprite(long, long, long, short, int, int,
                            unsigned char, unsigned char, long, long, long, long);
#pragma aux draw_hud_sprite "rotatesprite_" modify exact [eax edx ebx ecx];

void draw_pal_tile(unsigned x, unsigned y, short tile, signed char shade,
                   unsigned char flags, unsigned char palette)
{
    short angle;

    if (flags & 4)
        angle = 1024;
    else
        angle = 0;

    draw_hud_sprite((long)(x << 16), (long)(y << 16), 65536, angle,
                    tile, shade, palette, (unsigned char)(flags | 2),
                    window_x1, window_y1, window_x2, window_y2);
}

/* Register constraints only. Neither helper emits an instruction. */
extern unsigned char palette_al(unsigned char);
#pragma aux palette_al = parm nomemory [al] value [al] modify exact nomemory [];
extern unsigned y_edi(unsigned);
#pragma aux y_edi = parm nomemory [edi] value [edi] modify exact nomemory [];

extern int integer_abs(int);
#pragma aux integer_abs modify exact [eax];

void draw_scaled_tile(unsigned x, unsigned y, short tile, signed char shade,
                      unsigned char flags, short scale)
{
    short angle;
    unsigned char palette;

    if (flags & 4)
        angle = 1024;
    else
        angle = 0;

    palette = ((Sector *)((unsigned)sectors +
                (unsigned)player_sectors[my_index].sector * sizeof(Sector)))->palette;
    if (scale >= 0)
        draw_hud_sprite((long)(x << 16), (long)y_edi(y << 16),
                        (long)((unsigned)scale << 16),
                        angle, tile, shade, palette_al(palette),
                        (unsigned char)(flags | 2),
                        window_x1, window_y1, window_x2, window_y2);
    else
        draw_hud_sprite((long)(x << 16), (long)y_edi(y << 16),
                        65536 / integer_abs(scale),
                        angle, tile, shade, palette_al(palette),
                        (unsigned char)(flags | 2),
                        window_x1, window_y1, window_x2, window_y2);
}

/* This empty initializer lives in the shared zero block at the start
 * of CODE. The original decimal format is "%ld" in both releases. */
typedef struct { char text[80]; } Number;
extern const Number empty_number, empty_pair, empty_triple;
extern int xdim, ydim;
extern const char decimal_fmt[];
extern int sprintf(char *, const char *, ...);
#pragma aux sprintf parm caller [] modify exact [eax];

#define HUD_ZERO_TILE 3010
#define DIGIT_AT(pos, n) \
    draw_hud_sprite((long)((pos) << 16), (long)(y << 16), 65536, 0, \
                    HUD_ZERO_TILE + (digits.text[n] - '0'), shade, 0, flags, \
                    0, 0, xdim - 1, ydim - 1)

void draw_inventory_count(unsigned x, unsigned y, unsigned char value,
                          unsigned char shade, unsigned char flags)
{
    Number digits = empty_number;

    sprintf(digits.text, decimal_fmt, (long)value);
    if (value > 99) {
        DIGIT_AT(x - 4, 0);
        DIGIT_AT(x, 1);
        DIGIT_AT(x + 4, 2);
    } else if (value > 9) {
        DIGIT_AT(x, 0);
        DIGIT_AT(x + 4, 1);
    } else {
        DIGIT_AT(x + 4, 0);
    }
}

/* The two-digit display clamps both counts. The wider display uses
 * up to the first three characters, with a distinct one-digit alignment. */
#define PANEL_AT(pos, tile, tint, pal) \
    draw_hud_sprite((long)((pos) << 16), (long)(y << 16), 65536, 0, \
                    tile, tint, pal, 138, 0, 0, xdim - 1, ydim - 1)
#define PANEL_DIGIT(pos, n) \
    PANEL_AT(pos, HUD_ZERO_TILE + (digits.text[n] - '0'), shade, 0)

void draw_weapon_pair(short weapon, unsigned x, unsigned y,
                      long count, long maximum, unsigned char shade)
{
    Number digits = empty_pair;

    PANEL_AT(x - 7, HUD_ZERO_TILE + weapon + 1, shade - 10, 7);
    PANEL_AT(x - 3, HUD_ZERO_TILE + 10, shade, 0);
    PANEL_AT(x + 9, HUD_ZERO_TILE + 11, shade, 0);
    if (count > 99)
        count = 99;
    if (maximum > 99)
        maximum = 99;

    sprintf(digits.text, decimal_fmt, count);
    if (count > 9) {
        PANEL_DIGIT(x, 0);
        PANEL_DIGIT(x + 4, 1);
    } else {
        PANEL_DIGIT(x + 4, 0);
    }

    sprintf(digits.text, decimal_fmt, maximum);
    if (maximum > 9) {
        PANEL_DIGIT(x + 13, 0);
        PANEL_DIGIT(x + 17, 1);
    } else {
        PANEL_DIGIT(x + 13, 0);
    }
}

void draw_weapon_triple(unsigned char weapon, unsigned x, unsigned y,
                        long count, long maximum, unsigned char shade)
{
    Number digits = empty_triple;

    PANEL_AT(x - 7, HUD_ZERO_TILE + weapon + 1, shade - 10, 7);
    PANEL_AT(x - 4, HUD_ZERO_TILE + 10, shade, 0);
    PANEL_AT(x + 13, HUD_ZERO_TILE + 11, shade, 0);
    sprintf(digits.text, decimal_fmt, count);
    if (count > 99) {
        PANEL_DIGIT(x, 0);
        PANEL_DIGIT(x + 4, 1);
        PANEL_DIGIT(x + 8, 2);
    } else if (count > 9) {
        PANEL_DIGIT(x + 4, 0);
        PANEL_DIGIT(x + 8, 1);
    } else {
        PANEL_DIGIT(x + 8, 0);
    }

    sprintf(digits.text, decimal_fmt, maximum);
    if (maximum > 99) {
        PANEL_DIGIT(x + 17, 0);
        PANEL_DIGIT(x + 21, 1);
        PANEL_DIGIT(x + 25, 2);
    } else if (maximum > 9) {
        PANEL_DIGIT(x + 17, 0);
        PANEL_DIGIT(x + 21, 1);
    } else {
        PANEL_DIGIT(x + 25, 0);
    }
}

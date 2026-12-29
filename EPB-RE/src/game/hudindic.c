/*
 * Adapted from digitalnumber, displayinventory and displayfragbar in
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
#include "tileabi.h"

#define DIGITAL_ZERO 2472
extern char *ltoa(long, char *, unsigned);
extern unsigned wrap_strlen(const char *);
extern short tile_width[];

void draw_digital_number(unsigned x, unsigned y, long value,
                         unsigned char shade, unsigned char flags)
{
    short size, width, i, tile, start;
    /* The stack reserves 12 bytes before the saved Y coordinate.
     * Include space for the sign, ten digits and the terminator. */
    char text[12];

    ltoa(value, text, 10);
    size = wrap_strlen(text);
    width = 0;
    for (i = 0; i < size; ++i) {
        tile = DIGITAL_ZERO + text[i] - '0';
        width += tile_width[tile] + 1;
    }

    start = x - (width >> 1);
    width = 0;
    for (i = 0; i < size; ++i) {
        tile = DIGITAL_ZERO + text[i] - '0';
        draw_hud_sprite((long)((unsigned)(start + width) << 16), (long)(y << 16),
                        65536, 0, tile, shade, 0, flags, 0, 0, xdim - 1, ydim - 1);
        width += tile_width[tile] + 1;
    }
}

typedef struct {
    unsigned char prefix[796];
    short hologram;
    unsigned char gap1[28];
    short first_aid;
    unsigned char gap2[24];
    short heat;
    unsigned char gap3[48];
    short scuba, jetpack, steroids;
    unsigned char gap4[16];
    short boots;
    unsigned char gap5[43];
    unsigned char icon;
    unsigned char rest[44];
} Inventory;

typedef char InventorySizeCheck[sizeof(Inventory) == 1014 ? 1 : -1];
extern long screen_size, multimode;

#define ICON_AT(left, top, angle, pic, shade) \
    draw_hud_sprite((long)((unsigned)(left) << 16), (long)((unsigned)(top) << 16), \
                    65536, angle, pic, shade, 0, 18, window_x1, window_y1, window_x2, window_y2)

void draw_inventory(const Inventory *p)
{
    short items, j, x, y;

    /* Preserve the original accumulation order and 16-bit temporaries. */
    j = x = 0;
    items = (p->jetpack > 0) << 3;
    if (items & 8) ++j;
    items |= (p->scuba > 0) << 5;
    if (items & 32) ++j;
    items |= (p->steroids > 0) << 1;
    if (items & 2) ++j;
    items |= (p->hologram > 0) << 2;
    if (items & 4) ++j;
    items |= p->first_aid > 0;
    if (items & 1) ++j;
    items |= (p->heat > 0) << 4;
    if (items & 16) ++j;
    items |= (p->boots > 0) << 6;
    if (items & 64) ++j;

    x = 160 - j * 11;
    j = 0;
    if (screen_size > 4)
        y = 154;
    else
        y = 172;
    if (screen_size == 4) {
        if (multimode > 1)
            x += 56;
        else
            x += 65;
    }

    while (j <= 9) {
        if (items & (1 << j)) {
            switch (items & (1 << j)) {
            case 1:  ICON_AT(x, y, 0, 2460, 0); break;
            case 2:  ICON_AT(x + 1, y, 0, 2469, 0); break;
            case 4:  ICON_AT(x + 2, y, 0, 2470, 0); break;
            case 8:  ICON_AT(x, y, 0, 2467, 0); break;
            case 16: ICON_AT(x, y, 0, 2461, 0); break;
            case 32: ICON_AT(x, y, 0, 2468, 0); break;
            case 64: ICON_AT(x, y - 1, 0, 2463, 0); break;
            }
            x += 22;
            if (p->icon == j + 1)
                ICON_AT(x - 2, y + 19, 1024, 20, -32);
        }
        ++j;
    }
}

typedef struct {
    unsigned char palette;
    unsigned char rest[43];
} SpritePalette;

typedef char SpriteStrideCheck[sizeof(SpritePalette) == 44 ? 1 : -1];
extern SpritePalette sprite_palettes[];
extern char player_names[][32];
extern short connecthead, connectpoint2[];
extern char score_text[];
extern const char score_format[];
extern int sprintf(char *, const char *, ...);
#pragma aux sprintf parm caller [] modify exact [eax];
/* The small-font renderer capitalizes its input in place. */
extern unsigned mini_text(unsigned, unsigned, char *, unsigned char, unsigned char);

#define FRAG_BAR(x, y) \
    draw_hud_sprite(x, (y) << 16, 65600, 0, 2465, 0, 0, 218, 0, 0, xdim - 1, ydim - 1)
#define SCORE_COLOR(i) sprite_palettes[player_sectors[i].sprite].palette

void draw_frag_bar(void)
{
    short i, last;

    last = 0;
    for (i = connecthead; i >= 0; i = connectpoint2[i])
        if (i > last)
            last = i;

    /* Only the first row starts at zero. The other rows pass a raw
     * horizontal offset of 319 in the renderer's fixed-point units. */
    FRAG_BAR(0, 0);
    if (last >= 4)
        FRAG_BAR(319, 8);
    if (last >= 8)
        FRAG_BAR(319, 16);
    if (last >= 12)
        FRAG_BAR(319, 24);

    for (i = connecthead; i >= 0; i = connectpoint2[i]) {
        mini_text(21 + 73 * (i & 3), 2 + ((i & 28) << 1),
                  player_names[i], SCORE_COLOR(i), 154);
        sprintf(score_text, score_format, player_sectors[i].frags - player_sectors[i].self_frags);
        mini_text(67 + 73 * (i & 3), 2 + ((i & 28) << 1),
                  score_text, SCORE_COLOR(i), 154);
    }
}

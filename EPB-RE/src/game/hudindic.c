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

#include "player.h"
#include "hudabi.h"
#include "tileabi.h"
#include "world.h"
#include "actscale.h"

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

extern long screen_size, multimode;

#define ICON_AT(left, top, angle, pic, shade) \
    draw_hud_sprite((long)((unsigned)(left) << 16), (long)((unsigned)(top) << 16), \
                    65536, angle, pic, shade, 0, 18, window_x1, window_y1, window_x2, window_y2)

void draw_inventory(const struct Player *p)
{
    short items, j, x, y;

    /* Preserve the original accumulation order and 16-bit temporaries. */
    j = x = 0;
    items = (p->jetpack_amount > 0) << 3;
    if (items & 8) ++j;
    items |= (p->scuba_amount > 0) << 5;
    if (items & 32) ++j;
    items |= (p->steroids_amount > 0) << 1;
    if (items & 2) ++j;
    items |= (p->holoduke_amount > 0) << 2;
    if (items & 4) ++j;
    items |= p->firstaid_amount > 0;
    if (items & 1) ++j;
    items |= (p->heat_amount > 0) << 4;
    if (items & 16) ++j;
    items |= (p->boot_amount > 0) << 6;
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
            if (p->inven_icon == j + 1)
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

extern short myconnectindex;
extern long current_menu, coop;

/* The gauge uses the ordinary Watcom renderer call, while the
 * indicator routines above specify their clobbered registers. */
extern void rotatesprite(long, long, long, short, int, int, int, int, long, long, long, long);

#define MODE_MENU 1
#define KNEE_WEAPON 0
#ifdef GAME_UPDATE
#define HANDREMOTE_WEAPON 18
#define HANDBOMB_WEAPON 13
#else
#define HANDREMOTE_WEAPON 15
#define HANDBOMB_WEAPON 10
#endif
#define max(a, b) ((a) > (b) ? (a) : (b))
#define HEALTHBOX 30
#define AMMOBOX 31
#define INVENTORYBOX 33
#define KILLSICON 2458
#define FIRSTAID_ICON 2460
#define HEAT_ICON 2461
#define BOTTOMSTATUSBAR 2462
#define BOOT_ICON 2463
#define JETPACK_ICON 2467
#define AIRTANK_ICON 2468
#define STEROIDS_ICON 2469
#define HOLODUKE_ICON 2470
#define ACCESS_ICON 2471

extern unsigned char status_changed;
extern char percent[], item_on[], item_off[], automatic[];

extern void draw_inventory_count(unsigned, unsigned, unsigned char, unsigned char, unsigned char);
extern void draw_weapon_amounts(const struct Player *, unsigned, unsigned, unsigned);

struct StatusBar {
    short frag[16], got_access, last_extra, shield_amount, curr_weapon;
    short ammo_amount[17], holoduke_on;
    unsigned char gotweapon[17], inven_icon, jetpack_on, heat_on;
    short firstaid_amount, steroids_amount, holoduke_amount, jetpack_amount, heat_amount,
        scuba_amount, boot_amount;
};
typedef char status_size[sizeof(struct StatusBar) == 110 ? 1 : -1];
extern struct StatusBar sbar;

#define patchstatusbar(x1,y1,x2,y2)                                        \
{                                                                          \
    rotatesprite(0,(200-34)<<16,65536L,0,BOTTOMSTATUSBAR,4,0,10+16+64+128, \
        scale(x1,xdim,320),scale(y1,ydim,200),                             \
        scale(x2,xdim,320)-1,scale(y2,ydim,200)-1);                        \
}

/* The player and weapon slots are valid game indices. A nonzero
 * inventory icon is one of the seven items below. */
void coolgaugetext(short snum)
{
    struct Player *p;
    long i, j, o, ss, u;
    char permbit;

    p = &ps[snum];
    if (p->invdisptime > 0)
        draw_inventory(p);
    if (ps[snum].gm & MODE_MENU)
        if ((current_menu >= 400 && current_menu <= 405))
            return;
    ss = screen_size;
    if (ss < 4)
        return;
    if (multimode > 1 && coop != 1) {
        if (status_changed) {
            draw_frag_bar();
        } else {
            for (i = connecthead; i >= 0; i = connectpoint2[i])
                if (ps[i].frag != sbar.frag[i]) {
                    draw_frag_bar();
                    break;
                }
        }
        for (i = connecthead; i >= 0; i = connectpoint2[i])
            if (i != myconnectindex)
                sbar.frag[i] = ps[i].frag;
    }

    /* Compact screen. */
    if (ss == 4) {
        rotatesprite(5 << 16, (200 - 28) << 16, 65536L, 0, HEALTHBOX, 0, 21, 10 + 16, 0, 0,
                     xdim - 1, ydim - 1);
        if (p->inven_icon)
            rotatesprite(69 << 16, (200 - 30) << 16, 65536L, 0, INVENTORYBOX, 0, 21, 10 + 16, 0, 0,
                         xdim - 1, ydim - 1);
        if (sprite[p->i].pal == 1 && p->last_extra < 2)
            draw_digital_number(20, 200 - 17, 1, -16, 10 + 16);
        else
            draw_digital_number(20, 200 - 17, p->last_extra, -16, 10 + 16);
        rotatesprite(37 << 16, (200 - 28) << 16, 65536L, 0, AMMOBOX, 0, 21, 10 + 16, 0, 0, xdim - 1,
                     ydim - 1);
        if (p->curr_weapon == HANDREMOTE_WEAPON)
            i = HANDBOMB_WEAPON;
        else
            i = p->curr_weapon;
        draw_digital_number(53, 200 - 17, p->ammo_amount[i], -16, 10 + 16);
        o = 158;
        permbit = 0;
        if (p->inven_icon) {
            switch (p->inven_icon) {
            case 1:
                i = FIRSTAID_ICON;
                break;
            case 2:
                i = STEROIDS_ICON;
                break;
            case 3:
                i = HOLODUKE_ICON;
                break;
            case 4:
                i = JETPACK_ICON;
                break;
            case 5:
                i = HEAT_ICON;
                break;
            case 6:
                i = AIRTANK_ICON;
                break;
            case 7:
                i = BOOT_ICON;
                break;
            default:
                i = -1;
            }
            if (i >= 0)
                rotatesprite((231 - o) << 16, (200 - 21) << 16, 65536L, 0, i, 0, 0,
                             10 + 16 + permbit, 0, 0, xdim - 1, ydim - 1);
            mini_text(292 - 30 - o, 190, percent, 6, 10 + 16 + permbit);
            j = (long)0x80000000UL;
            switch (p->inven_icon) {
            case 1:
                i = p->firstaid_amount;
                break;
            case 2:
                i = ((p->steroids_amount + 3) >> 2);
                break;
            case 3:
                i = ((p->holoduke_amount + 15) / 24);
                j = p->holoduke_on;
                break;
            case 4:
                i = ((p->jetpack_amount + 15) >> 4);
                j = p->jetpack_on;
                break;
            case 5:
                i = p->heat_amount / 12;
                j = p->heat_on;
                break;
            case 6:
                i = ((p->scuba_amount + 63) >> 6);
                break;
            case 7:
                i = (p->boot_amount >> 1);
                break;
            }
            draw_inventory_count(284 - 30 - o, 200 - 6, (char)i, 0, 10 + permbit);
            if (j > 0)
                mini_text(288 - 30 - o, 180, item_on, 0, 10 + 16 + permbit);
            else if (j != (long)0x80000000UL)
                mini_text(284 - 30 - o, 180, item_off, 2, 10 + 16 + permbit);
            if (p->inven_icon >= 6)
                mini_text(284 - 35 - o, 180, automatic, 2, 10 + 16 + permbit);
        }
        return;
    }

    /* Full status bar. Compare fields before redrawing panels. */
    if (status_changed) {
        status_changed = 0;
        u = -1L;
    } else
        u = 0;
    if (sbar.frag[myconnectindex] != p->frag) {
        sbar.frag[myconnectindex] = p->frag;
        u |= 32768;
    }
    if (sbar.got_access != p->got_access) {
        sbar.got_access = p->got_access;
        u |= 16384;
    }
    if (sbar.last_extra != p->last_extra) {
        sbar.last_extra = p->last_extra;
        u |= 1;
    }
    if (sbar.shield_amount != p->shield_amount) {
        sbar.shield_amount = p->shield_amount;
        u |= 2;
    }
    if (sbar.curr_weapon != p->curr_weapon) {
        sbar.curr_weapon = p->curr_weapon;
        u |= (4 + 8 + 16 + 32 + 64 + 128 + 256 + 512 + 1024 + 65536L);
    }
    /* Both releases compare slots 1 through 9. */
    for (i = 1; i < 10; i++) {
        if (sbar.ammo_amount[i] != p->ammo_amount[i]) {
            sbar.ammo_amount[i] = p->ammo_amount[i];
            if (i < 9)
                u |= ((2 << i) + 1024);
            else
                u |= 65536L + 1024;
        }
        if (sbar.gotweapon[i] != p->gotweapon[i]) {
            sbar.gotweapon[i] = p->gotweapon[i];
            if (i < 9)
                u |= ((2 << i) + 1024);
            else
                u |= 65536L + 1024;
        }
    }

    if (sbar.inven_icon != p->inven_icon) {
        sbar.inven_icon = p->inven_icon;
        u |= (2048 + 4096 + 8192);
    }
    if (sbar.holoduke_on != p->holoduke_on) {
        sbar.holoduke_on = p->holoduke_on;
        u |= (4096 + 8192);
    }
    if (sbar.jetpack_on != p->jetpack_on) {
        sbar.jetpack_on = p->jetpack_on;
        u |= (4096 + 8192);
    }
    if (sbar.heat_on != p->heat_on) {
        sbar.heat_on = p->heat_on;
        u |= (4096 + 8192);
    }
    if (sbar.firstaid_amount != p->firstaid_amount) {
        sbar.firstaid_amount = p->firstaid_amount;
        u |= 8192;
    }
    if (sbar.steroids_amount != p->steroids_amount) {
        sbar.steroids_amount = p->steroids_amount;
        u |= 8192;
    }
    if (sbar.holoduke_amount != p->holoduke_amount) {
        sbar.holoduke_amount = p->holoduke_amount;
        u |= 8192;
    }
    if (sbar.jetpack_amount != p->jetpack_amount) {
        sbar.jetpack_amount = p->jetpack_amount;
        u |= 8192;
    }
    if (sbar.heat_amount != p->heat_amount) {
        sbar.heat_amount = p->heat_amount;
        u |= 8192;
    }
    if (sbar.scuba_amount != p->scuba_amount) {
        sbar.scuba_amount = p->scuba_amount;
        u |= 8192;
    }
    if (sbar.boot_amount != p->boot_amount) {
        sbar.boot_amount = p->boot_amount;
        u |= 8192;
    }

    if (u == 0)
        return;
    if (u == -1L) {
        patchstatusbar(0, 0, 320, 200);
        if (multimode > 1 && coop != 1)
            rotatesprite(277 << 16, (200 - 27) << 16, 65536L, 0, KILLSICON, 0, 0, 10 + 16 + 128, 0,
                         0, xdim - 1, ydim - 1);
    }
    if (multimode > 1 && coop != 1) {
        if (u & 32768) {
            if (u != -1L)
                patchstatusbar(276, 183, 299, 193);
            draw_digital_number(287, 200 - 17, max(p->frag - p->fraggedself, 0), -16,
                                10 + 16 + 128);
        }
    } else {
        if (u & 16384) {
            if (u != -1L)
                patchstatusbar(275, 182, 299, 194);
            if (p->got_access & 4)
                rotatesprite(275 << 16, 182 << 16, 65536L, 0, ACCESS_ICON, 0, 23, 10 + 16 + 128, 0,
                             0, xdim - 1, ydim - 1);
            if (p->got_access & 2)
                rotatesprite(288 << 16, 182 << 16, 65536L, 0, ACCESS_ICON, 0, 21, 10 + 16 + 128, 0,
                             0, xdim - 1, ydim - 1);
            if (p->got_access & 1)
                rotatesprite(281 << 16, 189 << 16, 65536L, 0, ACCESS_ICON, 0, 0, 10 + 16 + 128, 0,
                             0, xdim - 1, ydim - 1);
        }
    }

    if (u & (4 + 8 + 16 + 32 + 64 + 128 + 256 + 512 + 65536L))
        draw_weapon_amounts(p, 96, 182, u);
    if (u & 1) {
        if (u != -1L)
            patchstatusbar(20, 183, 43, 193);
        if (sprite[p->i].pal == 1 && p->last_extra < 2)
            draw_digital_number(32, 200 - 17, 1, -16, 10 + 16 + 128);
        else
            draw_digital_number(32, 200 - 17, p->last_extra, -16, 10 + 16 + 128);
    }
    if (u & 2) {
        if (u != -1L)
            patchstatusbar(52, 183, 75, 193);
        draw_digital_number(64, 200 - 17, p->shield_amount, -16, 10 + 16 + 128);
    }
    if (u & 1024) {
        if (u != -1L)
            patchstatusbar(196, 183, 219, 193);
        if (p->curr_weapon != KNEE_WEAPON) {
            if (p->curr_weapon == HANDREMOTE_WEAPON)
                i = HANDBOMB_WEAPON;
            else
                i = p->curr_weapon;
            draw_digital_number(230 - 22, 200 - 17, p->ammo_amount[i], -16, 10 + 16 + 128);
        }
    }

    if (u & (2048 + 4096 + 8192)) {
        if (u != -1L) {
            if (u & (2048 + 4096)) {
                patchstatusbar(231, 179, 265, 197);
            } else {
                patchstatusbar(250, 190, 261, 195);
            }
        }
        if (p->inven_icon) {
            o = 0;
            permbit = 128;
            if (u & (2048 + 4096)) {
                switch (p->inven_icon) {
                case 1:
                    i = FIRSTAID_ICON;
                    break;
                case 2:
                    i = STEROIDS_ICON;
                    break;
                case 3:
                    i = HOLODUKE_ICON;
                    break;
                case 4:
                    i = JETPACK_ICON;
                    break;
                case 5:
                    i = HEAT_ICON;
                    break;
                case 6:
                    i = AIRTANK_ICON;
                    break;
                case 7:
                    i = BOOT_ICON;
                    break;
                }
                rotatesprite((231 - o) << 16, (200 - 21) << 16, 65536L, 0, i, 0, 0,
                             10 + 16 + permbit, 0, 0, xdim - 1, ydim - 1);
                mini_text(292 - 30 - o, 190, percent, 6, 10 + 16 + permbit);
                if (p->inven_icon >= 6)
                    mini_text(284 - 35 - o, 180, automatic, 2, 10 + 16 + permbit);
            }
            if (u & (2048 + 4096)) {
                switch (p->inven_icon) {
                case 3:
                    j = p->holoduke_on;
                    break;
                case 4:
                    j = p->jetpack_on;
                    break;
                case 5:
                    j = p->heat_on;
                    break;
                default:
                    j = (long)0x80000000UL;
                }
                if (j > 0)
                    mini_text(288 - 30 - o, 180, item_on, 0, 10 + 16 + permbit);
                else if (j != (long)0x80000000UL)
                    mini_text(284 - 30 - o, 180, item_off, 2, 10 + 16 + permbit);
            }
            if (u & 8192) {
                switch (p->inven_icon) {
                case 1:
                    i = p->firstaid_amount;
                    break;
                case 2:
                    i = ((p->steroids_amount + 3) >> 2);
                    break;
                case 3:
                    i = ((p->holoduke_amount + 15) / 24);
                    break;
                case 4:
                    i = ((p->jetpack_amount + 15) >> 4);
                    break;
                case 5:
                    i = p->heat_amount / 12;
                    break;
                case 6:
                    i = ((p->scuba_amount + 63) >> 6);
                    break;
                case 7:
                    i = (p->boot_amount >> 1);
                    break;
                }
                draw_inventory_count(284 - 30 - o, 200 - 6, (char)i, 0, 10 + permbit);
            }
        }
    }
}

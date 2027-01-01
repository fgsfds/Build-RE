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

extern short camerasprite, myconnectindex, fistsign;
extern long reload_time;
extern unsigned long reserve;
extern void myos(unsigned, unsigned, short, signed char, unsigned char);
extern void draw_scaled_tile(unsigned, unsigned, short, signed char, unsigned char, short);
extern int tag_number(int, int, int, int);
extern void sound(short);

#ifdef GAME_UPDATE
#define RESERVE_X 85
#else
#define RESERVE_X 75
#endif

/* Each case uses the same calls in this order. Drawing the two numbers
 * before reloading shows the old counts for the entire current frame. */
#define WEAPON_PALETTE()                                                                           \
    do {                                                                                           \
        if (sprite[p->i].pal == 1)                                                                 \
            pal = 1;                                                                               \
        else                                                                                       \
            pal = sector[p->cursectnum].floorpal;                                                  \
    } while (0)

#define DRAW_GUN(tile, body_shade, icon_shade)                                                     \
    do {                                                                                           \
        if (*kb > 0 && *kb < 8)                                                                    \
            draw_pal_tile(weapon_xoffset + 164, looking_arc * 2 + 176 - gun_pos, 16 + (*kb >> 1),  \
                          gs, o, pal);                                                             \
        draw_pal_tile(weapon_xoffset + 164, looking_arc * 2 + 176 - gun_pos, tile, body_shade, o,  \
                      pal);                                                                        \
        draw_scaled_tile(50, 150, (tile) + 10, icon_shade, o, -2);                                 \
        tag_number(35, 170, p->loaded[p->curr_weapon], 0);                                         \
        tag_number(RESERVE_X, 170, reserve, 0);                                                    \
    } while (0)

/* The local player's clock reloads the viewed player's gun. Neither
 * release checks that the shared reserve can cover a complete refill. */
#define RELOAD(capacity, audible)                                                                  \
    do {                                                                                           \
        if (p->loaded[p->curr_weapon] <= 0) {                                                      \
            if (audible)                                                                           \
                sound(399);                                                                        \
            ps[myconnectindex].reload[p->curr_weapon]++;                                           \
            if (ps[myconnectindex].reload[p->curr_weapon] >= reload_time) {                        \
                ps[myconnectindex].reload[p->curr_weapon] = 0;                                     \
                p->loaded[p->curr_weapon] = capacity;                                              \
                reserve -= capacity;                                                               \
            }                                                                                      \
        }                                                                                          \
    } while (0)

void displayweapon(short snum)
{
    long gun_pos, looking_arc, cw;
    long weapon_xoffset, i;
    unsigned char o, pal;
    signed char gs;
    struct Player *p;
    short *kb;

    p = &ps[snum];
    kb = &p->kickback_pic;
    o = 0;
    looking_arc = klabs(p->look_ang) / 9;

    gs = sprite[p->i].shade;
#ifdef GAME_UPDATE
    /* The update overrides the sprite shade unconditionally. */
    gs = 10;
#else
    if (gs > 24)
        gs = 24;
#endif

    if (p->newowner >= 0 || camerasprite >= 0 || p->over_shoulder_on > 0 ||
        (sprite[p->i].pal != 1 && sprite[p->i].extra <= 0) || animatefist(gs, snum) ||
        animatetip(gs, snum) || animateaccess(gs, snum))
        return;

    gun_pos = 80 - p->weapon_pos * p->weapon_pos;

    weapon_xoffset = 70;
    weapon_xoffset -= sintable[((p->weapon_sway >> 1) + 512) & 2047] / 1536;
    weapon_xoffset -= 58 + p->weapon_ang;
    if (sprite[p->i].xrepeat < 32)
        gun_pos -= klabs(sintable[((unsigned long)p->weapon_sway << 2) & 2047] >> 9);
    else
        gun_pos -= klabs(sintable[(p->weapon_sway >> 1) & 2047] >> 10);

    gun_pos -= p->hard_landing << 3;

    if (p->last_weapon >= 0)
        cw = p->last_weapon;
    else
        cw = p->curr_weapon;

    if (sprite[p->i].xrepeat < 40) {
        if (p->jetpack_on == 0) {
            i = sprite[p->i].xvel;
            looking_arc += 32 - (i >> 1);
            fistsign += i >> 1;
        }
        cw = weapon_xoffset;
        weapon_xoffset += sintable[fistsign & 2047] >> 10;
        myos(weapon_xoffset + 250 - (p->look_ang >> 1),
             looking_arc + 258 - klabs(sintable[fistsign & 2047] >> 8), FIST, gs, o);
        weapon_xoffset = cw;
        weapon_xoffset -= sintable[fistsign & 2047] >> 10;
        myos(weapon_xoffset + 40 - (p->look_ang >> 1),
             looking_arc + 200 + klabs(sintable[fistsign & 2047] >> 8), FIST, gs, o | 4);
    } else {
        switch (cw) {

#ifdef GAME_UPDATE
        /* Paired slots share art. Even-numbered slots lower the gun
         * before the shared palette lookup and fall through. */
        case 6:
            gun_pos -= 45 + p->reload[p->curr_weapon] * 4;
            /* fall through */
        case 5:
            WEAPON_PALETTE();
            weapon_xoffset += 40;
            if (cw == 5)
                gun_pos -= 55 + p->reload[p->curr_weapon] * 4;
            DRAW_GUN(633, gs, 10);
            RELOAD(75, 1);
            break;

        case 8:
            gun_pos -= 50 + p->reload[p->curr_weapon] * 4;
            /* fall through */
        case 7:
            WEAPON_PALETTE();
            weapon_xoffset += 40;
            if (cw == 7)
                gun_pos -= 60 + p->reload[p->curr_weapon] * 4;
            DRAW_GUN(634, gs, 0);
            RELOAD(100, 1);
            break;

        case 2:
            gun_pos -= 65 + p->reload[p->curr_weapon] * 2;
            /* fall through */
        case 1:
            WEAPON_PALETTE();
            if (cw == 1)
                gun_pos -= 75 + p->reload[p->curr_weapon] * 2;
            DRAW_GUN(630, gs + 7, 10);
            RELOAD(12, 1);
            break;

        case 4:
            WEAPON_PALETTE();
            gun_pos -= 45 + p->reload[p->curr_weapon] * 4;
            weapon_xoffset += 35;
            DRAW_GUN(632, gs, 10);
            RELOAD(75, 1);
            break;

        case 3:
            WEAPON_PALETTE();
            gun_pos -= 45 + p->reload[p->curr_weapon] * 4;
            weapon_xoffset += 35;
            DRAW_GUN(631, gs + 7, 10);
            RELOAD(40, 1);
            break;
#else
        case 4:
            WEAPON_PALETTE();
            gun_pos -= 45 + p->reload[p->curr_weapon] * 4;
            weapon_xoffset += 40;
            DRAW_GUN(633, 0, 0);
            RELOAD(75, 1);
            break;

        case 5:
            WEAPON_PALETTE();
            weapon_xoffset += 40;
            gun_pos -= 40 + p->reload[p->curr_weapon] * 4;
            DRAW_GUN(634, 0, 0);
            RELOAD(100, 0);
            break;

        case 1:
            WEAPON_PALETTE();
            gun_pos -= 65 + p->reload[p->curr_weapon] * 4;
            DRAW_GUN(630, 10, 0);
            RELOAD(12, 0);
            break;

        case 3:
            WEAPON_PALETTE();
            gun_pos -= 45 + p->reload[p->curr_weapon] * 4;
            weapon_xoffset += 35;
            DRAW_GUN(632, 10, 0);
            RELOAD(75, 0);
            break;

        case 2:
            WEAPON_PALETTE();
            gun_pos -= 45 + p->reload[p->curr_weapon] * 4;
            weapon_xoffset += 35;
            DRAW_GUN(631, 10, 0);
            RELOAD(40, 0);
            break;
#endif
        }
    }
    displayloogie(snum);
}

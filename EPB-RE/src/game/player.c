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

/* EPB's panel, player state and targeting routines. The shared player
 * functions follow Duke's PLAYER.C. Keep 32-bit wrap in coordinate math
 * and the signed low word of the distance used by the update's scans. */
#include "actors.h"
#include "actabs.h"
#include "actshift.h"
#include "actscale.h"

#define APLAYER 532
#define JIBS6 2286
#define FLOORSLIME 200
#define SMALLSMOKE 2329
#define WATERBUBBLE 661
#define CLIPMASK0 0x10001
#define CLIPMASK1 0x1000040
#define ROTATEGUN 2360
#define ORGANTIC 2420
#define SHARK 1550
#define GREENSLIME 2370
#ifdef GAME_UPDATE
#define SHRINKER_WEAPON 14
#define FREEZE_WEAPON 17
#else
#define SHRINKER_WEAPON 11
#define FREEZE_WEAPON 14
#endif

extern unsigned char god, restorepalette, palette[], waterpal[], slimepal[];
extern short myconnectindex;
extern long coop;
extern void guts(spritetype *, short, short, short);
extern void updatesector(long, long, short *);
extern int hitscan(long, long, long, short, long, long, long, short *, short *, short *, long *,
                   long *, long *, unsigned long);
extern long FindDistance2D(long, long);
extern short badguy(spritetype *);
extern int cansee(long, long, long, short, long, long, long, short);

extern void draw_scaled_tile(unsigned, unsigned, short, signed char, unsigned char, short);
extern unsigned panel_light, panel_timer, panel_period;

void display_panel(int x, int y)
{
    /* Draw first. A timer value of zero toggles the following frame. */
    if (panel_light)
        draw_scaled_tile(x + 20ul, y + 10ul, 651, 0, 0, -2);
    else
        draw_scaled_tile(x + 20ul, y + 10ul, 652, 0, 0, -2);
    if (panel_timer % panel_period == 0) {
        if (panel_light)
            panel_light = 0;
        else
            panel_light = 1;
    }
    if (++panel_timer >= 32000)
        panel_timer = 0;
}

/* The update retains the entry but leaves the palette untouched. */
void setpal(struct Player *p)
{
#ifndef GAME_UPDATE
    if (p->heat_on) {
        p->palette = slimepal;
    } else {
        switch (sector[p->cursectnum].ceilingpicnum) {
        case FLOORSLIME:
        case FLOORSLIME + 1:
        case FLOORSLIME + 2:
            p->palette = slimepal;
            break;
        default:
            if (sector[p->cursectnum].lotag == 2)
                p->palette = waterpal;
            else
                p->palette = palette;
            break;
        }
    }
    restorepalette = 1;
#endif
}

#ifndef GAME_UPDATE

void incur_damage(struct Player *p)
{
    long damage, shield_damage;

    sprite[p->i].extra -= p->extra_extra8 >> 8;

    damage = sprite[p->i].extra - p->last_extra;

    if (damage < 0) {
        p->extra_extra8 = 0;

        if (p->shield_amount > 0) {
            shield_damage = damage * (20 + (krand() % 30)) / 100;
            damage -= shield_damage;

            p->shield_amount += shield_damage;

            if (p->shield_amount < 0) {
                damage += p->shield_amount;
                p->shield_amount = 0;
            }
        }

        sprite[p->i].extra = p->last_extra + damage;
    }
}

void quickkill(struct Player *p)
{
    p->pals[0] = 48;
    p->pals[1] = 48;
    p->pals[2] = 48;
    p->pals_time = 48;

    sprite[p->i].extra = 0;
    sprite[p->i].cstat |= 32768;
    if (god == 0)
        guts(&sprite[p->i], JIBS6, 8, myconnectindex);
}
#endif

void forceplayerangle(struct Player *p)
{
    short n;

    n = 128 - (krand() & 255);

    p->horiz += 64ul;
    p->return_to_center = 9;
    p->look_ang = n >> 1;
    p->rotscrnang = n >> 1;
}

void tracers(long x1, long y1, long z1, long x2, long y2, long z2, long n)
{
    long i, xv, yv, zv;
    short sect = -1;

    /* n is a nonnegative count. Keep the signed divisions before the distance test. */
    i = n + 1ul;
    xv = (long)(x2 - (unsigned long)x1) / i;
    yv = (long)(y2 - (unsigned long)y1) / i;
    zv = (long)(z2 - (unsigned long)z1) / i;

    if ((long)((unsigned long)klabs(x1 - (unsigned long)x2) + klabs(y1 - (unsigned long)y2)) < 3084)
        return;

    for (i = n; i > 0; i--) {
        x1 += (unsigned long)xv;
        y1 += (unsigned long)yv;
        z1 += (unsigned long)zv;
        updatesector(x1, y1, &sect);
        if (sect >= 0) {
            if (sector[sect].lotag == 2)
                EGS(sect, x1, y1, z1, WATERBUBBLE, -32, 4 + (krand() & 3), 4 + (krand() & 3),
                    krand() & 2047, 0, 0, ps[0].i, 5);
            else
                EGS(sect, x1, y1, z1, SMALLSMOKE, -32, 14, 14, 0, 0, 0, ps[0].i, 5);
        }
    }
}

long hits(short i)
{
    long sx, sy, sz;
    short sect, hw, hs;
    long zoff;

    if (sprite[i].picnum == APLAYER)
        zoff = 40 << 8;
    else
        zoff = 0;

    hitscan(sprite[i].x, sprite[i].y, sprite[i].z - (unsigned long)zoff, sprite[i].sectnum,
            sintable[(sprite[i].ang + 512) & 2047], sintable[sprite[i].ang & 2047], 0, &sect, &hw,
            &hs, &sx, &sy, &sz, CLIPMASK1);

    return FindDistance2D(sx - (unsigned long)sprite[i].x, sy - (unsigned long)sprite[i].y);
}

long hitasprite(short i, short *hitsp)
{
    long sx, sy, sz, zoff;
    short sect, hw;

    if (badguy(&sprite[i]))
        zoff = 42 << 8;
    else if (sprite[i].picnum == APLAYER)
        zoff = 39 << 8;
    else
        zoff = 0;

    hitscan(sprite[i].x, sprite[i].y, sprite[i].z - (unsigned long)zoff, sprite[i].sectnum,
            sintable[(sprite[i].ang + 512) & 2047], sintable[sprite[i].ang & 2047], 0, &sect, &hw,
            hitsp, &sx, &sy, &sz, CLIPMASK1);

    if (hw >= 0 && (wall[hw].cstat & 16) && badguy(&sprite[i]))
        return 1L << 30;

    return FindDistance2D(sx - (unsigned long)sprite[i].x, sy - (unsigned long)sprite[i].y);
}

long hitawall(struct Player *p, short *hitw)
{
    long sx, sy, sz;
    short sect, hs;

    hitscan(p->posx, p->posy, p->posz, p->cursectnum, sintable[(p->ang + 512) & 2047],
            sintable[p->ang & 2047], 0, &sect, hitw, &hs, &sx, &sy, &sz, CLIPMASK0);

    return FindDistance2D(sx - (unsigned long)p->posx, sy - (unsigned long)p->posy);
}

/* The priorities live in the code object, before the panel routine. */
struct status_order {
    short status[4];
};
extern const struct status_order aim_priorities;

short aim(spritetype *source, short spread)
{
    char shrinking, freezing;
    short i, best, angle, priority, visible;
    struct status_order order = aim_priorities;
    long dx1, dy1, dx2, dy2, dx3, dy3, nearest, distance;
    long xv, yv;

    angle = source->ang;

    best = -1;

    shrinking = source->picnum == APLAYER && ps[source->yvel].curr_weapon == SHRINKER_WEAPON;
    freezing = source->picnum == APLAYER && ps[source->yvel].curr_weapon == FREEZE_WEAPON;

    nearest = 0x7fffffff;

    dx1 = sintable[(angle + 512 - spread) & 2047];
    dy1 = sintable[(angle - spread) & 2047];
    dx2 = sintable[(angle + 512 + spread) & 2047];
    dy2 = sintable[(angle + spread) & 2047];

    dx3 = sintable[(angle + 512) & 2047];
    dy3 = sintable[angle & 2047];

    /* Prefer the first status list with a valid target. Within that list,
     * keep the nearest visible sprite inside the horizontal cone. */
    for (priority = 0; priority < 4; priority++) {
        if (best >= 0)
            break;

        for (i = headspritestat[order.status[priority]]; i >= 0; i = nextspritestat[i]) {
            if (sprite[i].xrepeat <= 0 || sprite[i].extra < 0 ||
                (sprite[i].cstat & 0x8101) != 0x101)
                continue;
            if (!badguy(&sprite[i]) && priority >= 2)
                continue;

            if (badguy(&sprite[i]) || sprite[i].picnum == APLAYER || sprite[i].picnum == SHARK) {
                if (sprite[i].picnum == APLAYER && coop == 1 && source->picnum == APLAYER &&
                    source != &sprite[i])
                    continue;

                if (shrinking && sprite[i].xrepeat < 30) {
                    switch (sprite[i].picnum) {
                    case SHARK:
                        continue;
                    case GREENSLIME:
                    case GREENSLIME + 1:
                    case GREENSLIME + 2:
                    case GREENSLIME + 3:
                    case GREENSLIME + 4:
                    case GREENSLIME + 5:
                    case GREENSLIME + 6:
                    case GREENSLIME + 7:
                        break;
                    default:
                        continue;
                    }
                }
                if (freezing && sprite[i].pal == 1)
                    continue;
            }

            xv = sprite[i].x - (unsigned long)source->x;
            yv = sprite[i].y - (unsigned long)source->y;

            if ((long)(dy1 * (unsigned long)xv) > (long)(dx1 * (unsigned long)yv) ||
                (long)(dy2 * (unsigned long)xv) < (long)(dx2 * (unsigned long)yv))
                continue;
            distance = mulscale(dx3, xv, 14) + (unsigned long)mulscale(dy3, yv, 14);
            if (distance <= 512 || distance >= nearest)
                continue;

            /* The angle slot now holds the vertical test. Check visibility even on a miss. */
            if (source->picnum == APLAYER)
                angle = klabs(scale(sprite[i].z - (unsigned long)source->z, 10, distance) -
                              (ps[source->yvel].horiz + (unsigned long)ps[source->yvel].horizoff -
                               100)) < 100;
            else
                angle = 1;

            if (sprite[i].picnum == ORGANTIC || sprite[i].picnum == ROTATEGUN)
                visible = cansee(sprite[i].x, sprite[i].y, sprite[i].z, sprite[i].sectnum,
                                 source->x, source->y, source->z - (32ul << 8), source->sectnum);
            else
                visible =
                    cansee(sprite[i].x, sprite[i].y, sprite[i].z - (32ul << 8), sprite[i].sectnum,
                           source->x, source->y, source->z - (32ul << 8), source->sectnum);
            if (angle && visible) {
                nearest = distance;
                best = i;
            }
        }
    }
    return best;
}

#ifdef GAME_UPDATE
extern int map_tile_family_a(spritetype *);
extern int map_tile_family_b(spritetype *);
extern long ldist(spritetype *, spritetype *);

/* Distances are signed words. A wrapped distance can beat a nearby
 * tile. On equality the earlier sprite keeps its place. */
#define NO_TARGET 65531

short nearest_b(short source)
{
    short i, selected;
    int closest = NO_TARGET;
    short distance;

    for (i = 0; i < 4096; ++i) {
        spritetype *candidate = &sprite[i];
        if (map_tile_family_b(candidate)) {
            distance = (short)ldist(&sprite[source], candidate);
            if (closest > distance) {
                selected = i;
                closest = distance;
            }
        }
    }
    if (closest == NO_TARGET)
        return -1;
    return selected;
}

short nearest_a(short source)
{
    short i, selected;
    int closest = NO_TARGET;
    short distance;

    for (i = 0; i < 4096; ++i) {
        spritetype *candidate = &sprite[i];
        if (map_tile_family_a(candidate)) {
            distance = (short)ldist(&sprite[source], candidate);
            if (closest > distance) {
                selected = i;
                closest = distance;
            }
        }
    }
    if (closest == NO_TARGET)
        return -1;
    return selected;
}
#endif

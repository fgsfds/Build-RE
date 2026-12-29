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

/* EPB's first fourteen ACTORS.C routines. The game runs on a flat
 * little-endian Watcom target. Wrap world coordinates at 32 bits
 * before signed comparisons, midpoints and arithmetic right shifts. */
#include "actors.h"
#include "actabs.h"
#include "actmul.h"

#define MAXINTERPOLATIONS 2048
#define MAXSTATUS 1024
#define TICSPERFRAME 4
#define PHEIGHT (38 << 8)

/* Keep the donor's names for the weapon slots and tile comparisons.
 * The update inserts three slots before these weapon pairs. */
#ifdef GAME_UPDATE
#define SLOT_SHIFT 3
#else
#define SLOT_SHIFT 0
#endif
#define KNEE_WEAPON 0
#define PISTOL_WEAPON (6 + SLOT_SHIFT)
#define SHOTGUN_WEAPON (7 + SLOT_SHIFT)
#define HANDBOMB_WEAPON (10 + SLOT_SHIFT)
#define SHRINKER_WEAPON (11 + SLOT_SHIFT)
#define TRIPBOMB_WEAPON (13 + SLOT_SHIFT)
#define HANDREMOTE_WEAPON (15 + SLOT_SHIFT)
#define GROW_WEAPON (16 + SLOT_SHIFT)
#define SHOTGUN_COCK 169
#define INSERT_CLIP 5
#define SELECT_WEAPON 219

#define MOONSKY1 80
#define BIGORBIT1 84
#define APLAYER 532
#define SHOTSPARK1 2595
#define CAMERA1 621
#define STATUE 753
#define STATUEFLASH 869
#define STRIPEBALL 901
#define QUEBALL 902
#define TREE1 908
#define TREE2 910
#define BOX 951
#define CONE 978
#define TIRE 990
#define PODFEM1 1294
#define FEM1 1312
#define FEM2 1317
#define FEM3 1321
#define FEM5 1323
#define FEM4 1325
#define FEM6 1334
#define FEM8 1336
#define SPACEMARINE 1353
#define FEM7 1395
#define DUKELYINGDEAD 1518
#define SHARK 1550
#define SHRINKSPARK 1646
#define MORTER 1650
#define LIZTROOP 1680
#define COMMANDER 1920
#define RECON 1960
#define TANK 1975
#define LIZMAN 2120
#define ROTATEGUN 2360
#define BOSS1 2630
#define BOSS2 2710
#define BOSS3 2760
#define FEM9 3450
#define BOSS4 4740
#define FEM10 4864

extern int numinterpolations, startofdynamicinterpolations;
extern long *curipos[], oldipos[], bakipos[];
extern long max_ammo[];
extern long wchoice[][17];
extern unsigned char clipping;
extern void FTA(short, struct Player *);
/* EPB calls sprite_actor under the donor's badguy name. These call
 * sites test AX. The classifier returns 1 or clears both AL and AH. */
extern short badguy(spritetype *);
extern short tempbuf[], tilesizy[];
extern unsigned char actor_flags[];
extern char checkhitceiling(short);
extern void checkhitwall(short, short, long, long, long, short);
extern void checkhitsprite(short, short);
extern void updatesector(long, long, short *);
extern int cansee(long, long, long, short, long, long, long, short);
extern long dist(spritetype *, spritetype *);
extern int changespritesect(short, short);
extern int clipmove(long *, long *, long *, short *, long, long, long, long, long, unsigned long);
#ifdef GAME_UPDATE
extern int map_tile_family_a(spritetype *);
extern int map_tile_family_b(spritetype *);
#endif

#define FLAMMABLE(tile)                                                                            \
    ((tile) == BOX || (tile) == TREE1 || (tile) == TREE2 || (tile) == TIRE || (tile) == CONE)
#define DIFF(a, b) ((long)((a) - (unsigned long)(b)))
#define MIDPOINT(a, b) ((long)((a) + (unsigned long)(b)) >> 1)
#define DIST_XY(a, b) ((long)((unsigned long)klabs(DIFF((a).x, (b).x)) + klabs(DIFF((a).y, (b).y))))
#define STEP(change, shift)                                                                        \
    ((unsigned long)((long)((unsigned long)(change) * TICSPERFRAME) >> (shift)))
#define CLIP_DELTA(change) ((unsigned long)(change) << 13)

/* Save each tick's starting positions. Rendering temporarily substitutes
 * interpolated coordinates, then restores the live positions. */
void updateinterpolations(void)
{
    long i;

    for (i = numinterpolations - 1; i >= 0; i--)
        oldipos[i] = *curipos[i];
}

void setinterpolation(long *posptr)
{
    long i;

    if (numinterpolations >= MAXINTERPOLATIONS)
        return;
    for (i = numinterpolations - 1; i >= 0; i--)
        if (curipos[i] == posptr)
            return;
    curipos[numinterpolations] = posptr;
    oldipos[numinterpolations] = *posptr;
    numinterpolations++;
}

void stopinterpolation(long *posptr)
{
    long i;

    for (i = numinterpolations - 1; i >= startofdynamicinterpolations; i--)
        if (curipos[i] == posptr) {
            numinterpolations--;
            oldipos[i] = oldipos[numinterpolations];
            bakipos[i] = bakipos[numinterpolations];
            curipos[i] = curipos[numinterpolations];
        }
}

void dointerpolations(long smoothratio)
{
    long i, j, previous, delta;

    delta = 0;
    j = 0;
    for (i = numinterpolations - 1; i >= 0; i--) {
        bakipos[i] = *curipos[i];
        previous = delta;
        delta = (*curipos[i]) - (unsigned long)oldipos[i];
        if (previous != delta)
            j = mulscale16(delta, smoothratio);
        *curipos[i] = oldipos[i] + (unsigned long)j;
    }
}

void restoreinterpolations(void)
{
    long i;

    for (i = numinterpolations - 1; i >= 0; i--)
        *curipos[i] = bakipos[i];
}

long ceilingspace(short sectnum)
{
    if ((sector[sectnum].ceilingstat & 1) && sector[sectnum].ceilingpal == 0) {
        switch (sector[sectnum].ceilingpicnum) {
        case MOONSKY1:
        case BIGORBIT1:
            return 1;
        }
    }
    return 0;
}

long floorspace(short sectnum)
{
    if ((sector[sectnum].floorstat & 1) && sector[sectnum].ceilingpal == 0) {
        switch (sector[sectnum].floorpicnum) {
        case MOONSKY1:
        case BIGORBIT1:
            return 1;
        }
    }
    return 0;
}

void addammo(short weapon, struct Player *p, short amount)
{
    p->ammo_amount[weapon] += amount;

    if (p->ammo_amount[weapon] > max_ammo[weapon])
        p->ammo_amount[weapon] = max_ammo[weapon];
}

void addweapon(struct Player *p, short weapon)
{
    if (p->gotweapon[weapon] == 0) {
        p->gotweapon[weapon] = 1;
        if (weapon == SHRINKER_WEAPON)
            p->gotweapon[GROW_WEAPON] = 1;
    }

    p->random_club_frame = 0;

    if (p->holster_weapon == 0) {
        p->weapon_pos = -1;
        p->last_weapon = p->curr_weapon;
    } else {
        p->weapon_pos = 10;
        p->holster_weapon = 0;
        p->last_weapon = -1;
    }

    p->kickback_pic = 0;
    p->curr_weapon = weapon;

    switch (weapon) {
    case KNEE_WEAPON:
    case TRIPBOMB_WEAPON:
    case HANDREMOTE_WEAPON:
    case HANDBOMB_WEAPON:
        break;
    case SHOTGUN_WEAPON:
        play_sprite_sound(SHOTGUN_COCK, p->i);
        break;
    case PISTOL_WEAPON:
        play_sprite_sound(INSERT_CLIP, p->i);
        break;
    default:
        play_sprite_sound(SELECT_WEAPON, p->i);
        break;
    }
}

void checkavailinven(struct Player *p)
{
    if (p->firstaid_amount > 0)
        p->inven_icon = 1;
    else if (p->steroids_amount > 0)
        p->inven_icon = 2;
    else if (p->holoduke_amount > 0)
        p->inven_icon = 3;
    else if (p->jetpack_amount > 0)
        p->inven_icon = 4;
    else if (p->heat_amount > 0)
        p->inven_icon = 5;
    else if (p->scuba_amount > 0)
        p->inven_icon = 6;
    else if (p->boot_amount > 0)
        p->inven_icon = 7;
    else
        p->inven_icon = 0;
}

/* Valid weapon indices are 0 through 16 in retail and 0 through 19
 * in the update. A requested or preferred slot can have ammo down
 * to -20. Keeping the current weapon requires a positive count. */
void checkavailweapon(struct Player *p)
{
    short i, snum;
    long weapon;

    if (p->wantweaponfire >= 0) {
        weapon = p->wantweaponfire;
        p->wantweaponfire = -1;

        if (weapon == p->curr_weapon)
            return;
        else if (p->gotweapon[weapon] && p->ammo_amount[weapon] >= -20) {
            addweapon(p, weapon);
            return;
        }
    }

    weapon = p->curr_weapon;
    if (p->gotweapon[weapon] && p->ammo_amount[weapon] > 0)
        return;

    snum = sprite[p->i].yvel;

    for (i = 0; i < 10; i++) {
        weapon = wchoice[snum][i];

        if (weapon == 0)
            weapon = 9;
        else
            weapon--;

        if (weapon == 0 || (p->gotweapon[weapon] && p->ammo_amount[weapon] >= -20))
            break;
    }

    if (i == 10)
        weapon = 0;

    p->last_weapon = p->curr_weapon;
    p->random_club_frame = 0;
    p->curr_weapon = weapon;
    p->kickback_pic = 0;
    if (p->holster_weapon == 1) {
        p->holster_weapon = 0;
        p->weapon_pos = 10;
    } else
        p->weapon_pos = -1;
}

long ifsquished(short i, short p)
{
    sectortype *sc;
    char crushed;
    long clearance;

    if (sprite[i].picnum == APLAYER && clipping)
        return 0;

    sc = &sector[sprite[i].sectnum];
    clearance = sc->floorz - (unsigned long)sc->ceilingz;

    if (sc->lotag != 23) {
        if (sprite[i].pal == 1)
            crushed = clearance < (32 << 8) && (sc->lotag & 32768) == 0;
        else
            crushed = clearance < (12 << 8);
    } else
        crushed = 0;

    if (crushed) {
        FTA(10, &ps[p]);

        if (badguy(&sprite[i]))
            sprite[i].xvel = 0;

        if (sprite[i].pal == 1) {
            hittype[i].picnum = SHOTSPARK1;
            hittype[i].extra = 1;
            return 0;
        }

        return 1;
    }
    return 0;
}

/* The seven status lists are visited in the order stored immediately
 * before the actor code. The retail image has another table between
 * this one and the first instruction. See game_sprite_state_setup.asm. */
struct BlastOrder {
    unsigned char list[7];
};
extern const struct BlastOrder blast_order;

/* As in stand.c, address the native frame by its flat DOS address.
 * Build's updatesector can preserve a valid incoming sector verbatim.
 * Each bit pattern is valid in an unpadded Watcom unsigned short. */
#define FRAME_WORD(slot) (*(const unsigned short *)(unsigned long)&(slot))

void hitradius(short i, long r, long hp1, long hp2, long hp3, long hp4)
{
    spritetype *s, *sj;
    walltype *wal;
    long d, q, x1, y1;
    long cursor, count, current, startwall, endwall, neighbor;
    short j, k, p, x, nextj;
    /* Keep the hint at entry ESP - 20 (ESP + 56 after the prologue).
     * For the first nearby wall supply a valid sector or -1 in that
     * word. Subsequent walls reuse the preceding updatesector result. */
    unsigned short hint;
    struct BlastOrder statlist = blast_order;
    short *pending = tempbuf;

    s = &sprite[i];

    /* These projectile tiles skip the ceiling and wall pass. */
    if (s->picnum == 638 || (s->picnum == 639 && s->xrepeat < 11))
        goto damage_sprites;

    if (s->picnum != SHRINKSPARK) {
        /* Discover adjacent sectors once, through walls inside the radius. */
        pending[0] = s->sectnum;
        cursor = 0;
        count = 1;

        do {
            current = pending[cursor++];
            if ((DIFF(sector[current].ceilingz, s->z) >> 8) < r) {
                d = DIST_XY(wall[sector[current].wallptr], *s);
                if (d < r)
                    checkhitceiling(current);
                else {
                    d = DIST_XY(wall[wall[wall[sector[current].wallptr].point2].point2], *s);
                    if (d < r)
                        checkhitceiling(current);
                }
            }

            startwall = sector[current].wallptr;
            endwall = startwall + sector[current].wallnum;
            for (x = startwall, wal = &wall[startwall]; x < endwall; x++, wal++)
                if ((DIST_XY((*wal), *s)) < r) {
                    neighbor = wal->nextsector;
                    if (neighbor >= 0) {
                        for (current = count - 1; current >= 0; current--)
                            if (pending[current] == neighbor)
                                break;
                        if (current < 0)
                            pending[count++] = neighbor;
                    }
                    x1 = MIDPOINT(MIDPOINT(wal->x, wall[wal->point2].x), s->x);
                    y1 = MIDPOINT(MIDPOINT(wal->y, wall[wal->point2].y), s->y);
                    updatesector(x1, y1, (short *)(unsigned long)&hint);
                    if ((short)FRAME_WORD(hint) >= 0 &&
                        cansee(x1, y1, s->z, (short)FRAME_WORD(hint), s->x, s->y, s->z,
                               s->sectnum))
                        checkhitwall(i, x, wal->x, wal->y, s->z, s->picnum);
                }
        } while (cursor < count);
    }

damage_sprites:
    /* One vertical jitter is shared by the visibility checks. */
    q = -(16 << 8) + (krand() & ((32 << 8) - 1));

    for (x = 0; x < 7; x++) {
        j = headspritestat[statlist.list[x]];
        while (j >= 0) {
            nextj = nextspritestat[j];
            sj = &sprite[j];

            if (x == 0 || x >= 5 || FLAMMABLE(sj->picnum)) {
                if (s->picnum != SHRINKSPARK || (sj->cstat & 257))
                    if (dist(s, sj) < r) {
                        if (badguy(sj) &&
                            !cansee(sj->x, sj->y, sj->z + (unsigned long)q, sj->sectnum, s->x, s->y,
                                    s->z + (unsigned long)q, s->sectnum))
                            goto next_sprite;
                        checkhitsprite(j, i);
                    }
            } else if (sj->extra >= 0 && sj != s &&
                       (sj->picnum == TRIPBOMB || badguy(sj) || sj->picnum == QUEBALL ||
                        sj->picnum == STRIPEBALL || (sj->cstat & 257) ||
                        sj->picnum == DUKELYINGDEAD)) {
                if (s->picnum == SHRINKSPARK && sj->picnum != SHARK &&
                    (j == s->owner || sj->xrepeat < 24)) {
                    j = nextj;
                    continue;
                }
                if (s->picnum == MORTER && j == s->owner) {
                    j = nextj;
                    continue;
                }

                if (sj->picnum == APLAYER)
                    sj->z -= (unsigned long)PHEIGHT;
                d = dist(s, sj);
                if (sj->picnum == APLAYER)
                    sj->z += (unsigned long)PHEIGHT;

                if (d < r && cansee(sj->x, sj->y, sj->z - (8ul << 8), sj->sectnum, s->x, s->y,
                                    s->z - (12ul << 8), s->sectnum)) {
                    hittype[j].ang = getangle(DIFF(sj->x, s->x), DIFF(sj->y, s->y));

                    if (s->picnum == 638 && sj->extra > 0)
                        hittype[j].picnum = 638;
                    else {
                        if (s->picnum == SHRINKSPARK)
                            hittype[j].picnum = SHRINKSPARK;
                        else
                            hittype[j].picnum = RADIUSEXPLOSION;
                    }

                    if (s->picnum != SHRINKSPARK) {
                        /* Choose a half-open damage interval by distance. */
                        if (d < r / 3) {
                            if (hp4 == hp3)
                                hp4 += 1ul;
                            hittype[j].extra = (unsigned long)hp3 + (krand() % DIFF(hp4, hp3));
                        } else if (d < (long)(2ul * r) / 3) {
                            if (hp3 == hp2)
                                hp3 += 1ul;
                            hittype[j].extra = (unsigned long)hp2 + (krand() % DIFF(hp3, hp2));
                        } else if (d < r) {
                            if (hp2 == hp1)
                                hp2 += 1ul;
                            hittype[j].extra = (unsigned long)hp1 + (krand() % DIFF(hp2, hp1));
                        }

                        if (sprite[j].picnum != TANK && sprite[j].picnum != ROTATEGUN &&
                            sprite[j].picnum != RECON && sprite[j].picnum != BOSS1 &&
                            sprite[j].picnum != BOSS2 && sprite[j].picnum != BOSS3 &&
                            sprite[j].picnum != BOSS4) {
                            if (sj->xvel < 0)
                                sj->xvel = 0;
                            sj->xvel += (s->extra * 4);
                        }

                        if (sj->picnum == PODFEM1 || sj->picnum == FEM1 || sj->picnum == FEM2 ||
                            sj->picnum == FEM3 || sj->picnum == FEM4 || sj->picnum == FEM5 ||
                            sj->picnum == FEM6 || sj->picnum == FEM7 || sj->picnum == FEM8 ||
                            sj->picnum == FEM9 || sj->picnum == FEM10 || sj->picnum == STATUE ||
                            sj->picnum == STATUEFLASH || sj->picnum == SPACEMARINE ||
                            sj->picnum == QUEBALL || sj->picnum == STRIPEBALL)
                            checkhitsprite(j, i);
                    } else if (s->extra == 0)
                        hittype[j].extra = 0;

                    if (sj->picnum != RADIUSEXPLOSION && s->owner >= 0 &&
                        sprite[s->owner].statnum < MAXSTATUS) {
                        if (sj->picnum == APLAYER) {
                            p = sj->yvel;
                            if (ps[p].newowner >= 0) {
                                /* Release active cameras without repositioning the player. */
                                k = headspritestat[1];
                                while (k >= 0) {
                                    if (sprite[k].picnum == CAMERA1)
                                        sprite[k].yvel = 0;
                                    k = nextspritestat[k];
                                }
                            }
                        }
                        hittype[j].owner = s->owner;
                    }
                }
            }
        next_sprite:
            j = nextj;
        }
    }
}

/* clipmove returns collision bits in the low word. Reject a forbidden
 * sector by undoing the move and reporting the sector collision. */
int movesprite(short index, long xchange, long ychange, long zchange, unsigned long cliptype)
{
    long z, h, oldx, oldy;
    short collision, candidate, radius;
    char actor;

#ifdef GAME_UPDATE
    actor = map_tile_family_a(&sprite[index]) || map_tile_family_b(&sprite[index]);
#else
    actor = badguy(&sprite[index]);
#endif

    if (sprite[index].statnum == 5 || (actor && sprite[index].xrepeat < 4)) {
        sprite[index].x += STEP(xchange, 2);
        sprite[index].y += STEP(ychange, 2);
        sprite[index].z += STEP(zchange, 2);
        if (actor)
            setsprite(index, sprite[index].x, sprite[index].y, sprite[index].z);
        return 0;
    }

    candidate = sprite[index].sectnum;

    z = sprite[index].z;
    h = ((tilesizy[sprite[index].picnum] * sprite[index].yrepeat) * 2);
    z -= (unsigned long)h;

    if (actor) {
        oldx = sprite[index].x;
        oldy = sprite[index].y;

        if (sprite[index].xrepeat > 60)
            collision =
                clipmove(&sprite[index].x, &sprite[index].y, &z, &candidate, CLIP_DELTA(xchange),
                         CLIP_DELTA(ychange), 1024L, (4 << 8), (4 << 8), cliptype);
        else {
            if (sprite[index].picnum == LIZMAN)
                radius = 292L;
            else if ((actor_flags[sprite[index].picnum] & 3))
                radius = sprite[index].clipdist << 2;
            else
                radius = 192L;

            collision =
                clipmove(&sprite[index].x, &sprite[index].y, &z, &candidate, CLIP_DELTA(xchange),
                         CLIP_DELTA(ychange), radius, (4 << 8), (4 << 8), cliptype);
        }

        if (candidate < 0 ||
            (candidate >= 0 &&
             ((hittype[index].actorstayput >= 0 && hittype[index].actorstayput != candidate) ||
              ((sprite[index].picnum == BOSS2) && sprite[index].pal == 0 &&
               sector[candidate].lotag != 3) ||
              ((sprite[index].picnum == BOSS1 || sprite[index].picnum == BOSS2) &&
               sector[candidate].lotag == 1) ||
              (sector[candidate].lotag == 1 &&
               (sprite[index].picnum == LIZMAN ||
                (sprite[index].picnum == LIZTROOP && sprite[index].zvel == 0)))))) {
            sprite[index].x = oldx;
            sprite[index].y = oldy;
            /* clipmove can return sector -1. Before clamping, EPB
             * still reads the tag one record before sector[0].
             * Use a flat address so no out-of-range C subscript is formed. */
            if (*(const short *)((unsigned long)&sector[0].lotag +
                                 (unsigned long)candidate * sizeof(sectortype)) == 1 &&
                sprite[index].picnum == LIZMAN)
                sprite[index].ang = (krand() & 2047);
            else if ((hittype[index].temp_data[0] & 3) == 1 && sprite[index].picnum != COMMANDER)
                sprite[index].ang = (krand() & 2047);
            setsprite(index, oldx, oldy, sprite[index].z);
            if (candidate < 0)
                candidate = 0;
            return 16384 + candidate;
        }
        if ((collision & 49152) >= 32768 && (hittype[index].cgg == 0))
            sprite[index].ang += 768;
    } else {
        if (sprite[index].statnum == 4)
            collision =
                clipmove(&sprite[index].x, &sprite[index].y, &z, &candidate, CLIP_DELTA(xchange),
                         CLIP_DELTA(ychange), 8L, (4 << 8), (4 << 8), cliptype);
        else
            collision = clipmove(&sprite[index].x, &sprite[index].y, &z, &candidate,
                                 CLIP_DELTA(xchange), CLIP_DELTA(ychange),
                                 (long)(sprite[index].clipdist << 2), (4 << 8), (4 << 8), cliptype);
    }

    if (candidate >= 0 && candidate != sprite[index].sectnum)
        changespritesect(index, candidate);
    z = sprite[index].z + STEP(zchange, 3);
    if ((z > hittype[index].ceilingz) && (z <= hittype[index].floorz))
        sprite[index].z = z;
    else {
        /* A blocked downward step lays these four projectiles flat. */
        if (z > hittype[index].floorz &&
            (sprite[index].picnum == 639 || sprite[index].picnum == 635 ||
             sprite[index].picnum == 638 || sprite[index].picnum == 637))
            sprite[index].cstat = 32;
        if (collision == 0)
            return 16384 + candidate;
    }

    return collision;
}

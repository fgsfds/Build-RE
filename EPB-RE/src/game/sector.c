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

// SOURCE CODE FOR DUKE NUKEM 3D IS COPYRIGHTED BY TODD REPLOGLE AND MAY
// _NOT_ BE DISTRIBUTED EXCEPT AS AUTHORIZED BY 3DREALMS ENTERTAINMENT.

/* EPB sector mechanisms, adapted from the GPL release of Duke's SECTOR.C.
 * The original source notice above is retained with the GPL header. */
#include "actors.h"
#include "actabs.h"
#include "gameio.h"
#include "wallanim.h"

#define MUSICANDSFX 5
#define MAXANIMATES 64
#define TICSPERFRAME 4
#define MOVEFIFOSIZ 256
#define ELEVATOR_OFF 73
#define ELEVATOR_ON 71
#define min(a, b) ((a) < (b) ? (a) : (b))
#define max(a, b) ((a) > (b) ? (a) : (b))

#define DOORTILE5 150
#define DOORTILE6 151
#define DOORTILE1 152
#define DOORTILE2 153
#define DOORTILE3 154
#define DOORTILE4 155
#define DOORTILE7 156
#define DOORTILE8 157
#define DOORTILE9 158
#define DOORTILE10 159
#define DOORTILE22 395
#define DOORTILE18 447
#define DOORTILE19 448
#define DOORTILE20 449
#define DOORTILE14 717
#define DOORTILE16 781
#define DOORTILE15 1102
#define DOORTILE21 1144
#define DOORTILE17 1169
#define DOORTILE11 1178
#define DOORTILE12 1179
#define DOORTILE23 4391

#define SECTOREFFECTOR 1
#define ACTIVATORLOCKED 4
#define MASTERSWITCH 8
#define RESPAWN 9
#define BIGFORCE 230
#define APLAYER 532
#define TRANSPORTERSTAR 1630

extern long monsters_off;
extern short cyclers[][6], numcyclers;
extern short badguypic(short);
extern void FTA(short, struct Player *);
extern int nextsectorneighborz(int, long, int, int);

extern char haltsoundhack;
extern short headspritesect[], nextspritesect[];
extern unsigned char soundm[NUM_SOUNDS];
extern short connecthead, connectpoint2[], myconnectindex, screenpeek, camsprite;
extern long myz, myzvel, myzbak[], movefifoplc, multimode;
extern long animatecnt, *animateptr[], animategoal[], animatevel[];
extern short animatesect[];
extern void stop_last_voice(short);
extern long FindDistance2D(long, long), FindDistance3D(long, long, long);
extern void setinterpolation(long *), stopinterpolation(long *);
extern void xyzmirror(short, short);

short callsound(short sn, short source)
{
    short i;

    /* A split door can suppress exactly one call. Map sound tags must
     * index soundm. The original marker cutoff is higher than NUM_SOUNDS. */
    if (haltsoundhack) {
        haltsoundhack = 0;
        return -1;
    }

    i = headspritesect[sn];
    while (i >= 0) {
        if (sprite[i].picnum == MUSICANDSFX && sprite[i].lotag < 1000) {
            if (source == -1)
                source = i;

            if (hittype[i].temp_data[0] == 0) {
                if ((soundm[sprite[i].lotag] & 16) == 0) {
                    if (sprite[i].lotag) {
                        play_sprite_sound(sprite[i].lotag, source);
                        if (sprite[i].hitag && sprite[i].lotag != sprite[i].hitag &&
                            sprite[i].hitag < NUM_SOUNDS)
                            stop_last_voice(sprite[i].hitag);
                    }

                    if ((sector[sprite[i].sectnum].lotag & 0xff) != 22)
                        hittype[i].temp_data[0] = 1;
                }
            } else if (sprite[i].hitag < NUM_SOUNDS) {
                if (sprite[i].hitag)
                    play_sprite_sound(sprite[i].hitag, source);
                if ((soundm[sprite[i].lotag] & 1) ||
                    (sprite[i].hitag && sprite[i].hitag != sprite[i].lotag))
                    stop_last_voice(sprite[i].lotag);
                hittype[i].temp_data[0] = 0;
            }
            return sprite[i].lotag;
        }
        i = nextspritesect[i];
    }
    return -1;
}

short check_activator_motion(short lotag)
{
    short i, j;
    spritetype *s;

    i = headspritestat[8];
    while (i >= 0) {
        if (sprite[i].lotag == lotag) {
            s = &sprite[i];

            /* Check direct animation and tagged sector effectors. */
            for (j = animatecnt - 1; j >= 0; j--)
                if (s->sectnum == animatesect[j])
                    return 1;

            j = headspritestat[3];
            while (j >= 0) {
                if (s->sectnum == sprite[j].sectnum) {
                    switch (sprite[j].lotag) {
                    case 11:
                    case 30:
                        if (hittype[j].temp_data[4])
                            return 1;
                        break;
                    case 18:
                    case 20:
                    case 31:
                    case 32:
                        if (hittype[j].temp_data[0])
                            return 1;
                        break;
                    }
                }
                j = nextspritestat[j];
            }
        }
        i = nextspritestat[i];
    }
    return 0;
}

char isadoorwall(short tile)
{
    switch (tile) {
    case DOORTILE1:
    case DOORTILE2:
    case DOORTILE3:
    case DOORTILE4:
    case DOORTILE5:
    case DOORTILE6:
    case DOORTILE7:
    case DOORTILE8:
    case DOORTILE9:
    case DOORTILE10:
    case DOORTILE11:
    case DOORTILE12:
    case DOORTILE14:
    case DOORTILE15:
    case DOORTILE16:
    case DOORTILE17:
    case DOORTILE18:
    case DOORTILE19:
    case DOORTILE20:
    case DOORTILE21:
    case DOORTILE22:
    case DOORTILE23:
        return 1;
    }
    return 0;
}

char isanunderoperator(short lotag)
{
    switch (lotag & 0xff) {
    case 15:
    case 16:
    case 17:
    case 18:
    case 19:
    case 22:
    case 26:
        return 1;
    }
    return 0;
}

char isanearoperator(short lotag)
{
    switch (lotag & 0xff) {
    case 9:
    case 15:
    case 16:
    case 17:
    case 18:
    case 19:
    case 20:
    case 21:
    case 22:
    case 23:
    case 25:
    case 26:
    case 29:
        return 1;
    }
    return 0;
}

short checkcursectnums(short sect)
{
    short i;
    for (i = connecthead; i >= 0; i = connectpoint2[i])
        if (sprite[ps[i].i].sectnum == sect)
            return i;
    return -1;
}

long ldist(spritetype *s1, spritetype *s2)
{
    long vx, vy;
    vx = (unsigned long)s1->x - s2->x;
    vy = (unsigned long)s1->y - s2->y;
    return FindDistance2D(vx, vy) + 1UL;
}

long dist(spritetype *s1, spritetype *s2)
{
    long vx, vy, vz;
    vx = (unsigned long)s1->x - s2->x;
    vy = (unsigned long)s1->y - s2->y;
    vz = (unsigned long)s1->z - s2->z;
    return FindDistance3D(vx, vy, vz >> 4);
}

short findplayer(spritetype *s, long *d)
{
    short j, closest_player;
    long x, closest;

    /* The differences wrap at 32 bits, and vertical travel uses 16:1 units.
     * Distances use the previous positions. A single player is always
     * selected, even if the sprite would fail the multiplayer health test. */
    if (multimode < 2) {
        *d = (unsigned long)klabs((unsigned long)ps[myconnectindex].oposx - s->x) +
             klabs((unsigned long)ps[myconnectindex].oposy - s->y) +
             (klabs((unsigned long)ps[myconnectindex].oposz - s->z + (28 << 8)) >> 4);
        return myconnectindex;
    }

    closest = 0x7fffffff;
    closest_player = 0;

    for (j = connecthead; j >= 0; j = connectpoint2[j]) {
        x = (unsigned long)klabs((unsigned long)ps[j].oposx - s->x) +
            klabs((unsigned long)ps[j].oposy - s->y) +
            (klabs((unsigned long)ps[j].oposz - s->z + (28 << 8)) >> 4);
        if (x < closest && sprite[ps[j].i].extra > 0) {
            closest_player = j;
            closest = x;
        }
    }

    *d = closest;
    return closest_player;
}

short findotherplayer(short p, long *d)
{
    short j, closest_player;
    long x, closest;

    closest = 0x7fffffff;
    closest_player = p;

    for (j = connecthead; j >= 0; j = connectpoint2[j])
        if (p != j && sprite[ps[j].i].extra > 0) {
            x = (unsigned long)klabs((unsigned long)ps[j].oposx - ps[p].posx) +
                klabs((unsigned long)ps[j].oposy - ps[p].posy) +
                (klabs((unsigned long)ps[j].oposz - ps[p].posz) >> 4);

            if (x < closest) {
                closest_player = j;
                closest = x;
            }
        }

    *d = closest;
    return closest_player;
}

void doanimations(void)
{
    long i, j, value, p, step, sector_id;

    for (i = animatecnt - 1; i >= 0; i--) {
        value = *animateptr[i];
        step = (unsigned long)animatevel[i] * TICSPERFRAME;
        sector_id = animatesect[i];

        if (value == animategoal[i]) {
            stopinterpolation(animateptr[i]);

            /* Swap in the last entry before checking the ceiling rule.
             * Sound still belongs to the sector that just finished. */
            animatecnt--;
            animateptr[i] = animateptr[animatecnt];
            animategoal[i] = animategoal[animatecnt];
            animatevel[i] = animatevel[animatecnt];
            animatesect[i] = animatesect[animatecnt];
            if ((sector[animatesect[i]].lotag == 18 || sector[animatesect[i]].lotag == 19) &&
                animateptr[i] == &sector[animatesect[i]].ceilingz)
                continue;

            if ((sector[sector_id].lotag & 0xff) != 22)
                callsound(sector_id, -1);

            continue;
        }

        if (step > 0)
            value = min((long)(value + (unsigned long)step), animategoal[i]);
        else
            value = max((long)(value + (unsigned long)step), animategoal[i]);

        /* Riders and sprites take the full step, even if the floor
         * itself reaches its target in less than one step. */
        if (animateptr[i] == &sector[animatesect[i]].floorz) {
            for (p = connecthead; p >= 0; p = connectpoint2[p])
                if (ps[p].cursectnum == sector_id &&
                    (long)((unsigned long)sector[sector_id].floorz - ps[p].posz) < (64 << 8) &&
                    sprite[ps[p].i].owner >= 0) {
                    ps[p].posz += (unsigned long)step;
                    ps[p].poszv = 0;
                    if (p == myconnectindex) {
                        myz += (unsigned long)step;
                        myzvel = 0;
                        myzbak[(movefifoplc - 1UL) & (MOVEFIFOSIZ - 1)] = ps[p].posz;
                    }
                }

            for (j = headspritesect[sector_id]; j >= 0; j = nextspritesect[j])
                if (sprite[j].statnum != 3) {
                    hittype[j].bposz = sprite[j].z;
                    sprite[j].z += (unsigned long)step;
                    hittype[j].floorz = sector[sector_id].floorz + (unsigned long)step;
                }
        }

        *animateptr[i] = value;
    }
}

int getanimationgoal(long *animptr)
{
    long i, j;

    j = -1;
    for (i = animatecnt - 1; i >= 0; i--)
        if (animptr == animateptr[i]) {
            j = i;
            break;
        }
    return j;
}

int setanimation(short animsect, long *animptr, long goal, long speed)
{
    long i, j;

    /* At capacity even replacing an existing goal fails. */
    if (animatecnt >= MAXANIMATES - 1)
        return -1;

    j = animatecnt;
    for (i = 0; i < animatecnt; i++)
        if (animptr == animateptr[i]) {
            j = i;
            break;
        }

    animatesect[j] = animsect;
    animateptr[j] = animptr;
    animategoal[j] = goal;
    if (goal >= *animptr)
        animatevel[j] = speed;
    else
        animatevel[j] = 0UL - speed;

    if (j == animatecnt)
        animatecnt++;

    setinterpolation(animptr);

    return j;
}

void animatecamsprite(void)
{
    short i;

    if (camsprite <= 0)
        return;

    i = camsprite;

    if (hittype[i].temp_data[0] >= 11) {
        hittype[i].temp_data[0] = 0;

        if (ps[screenpeek].newowner >= 0)
            sprite[i].owner = ps[screenpeek].newowner;
        else if (sprite[i].owner >= 0 && dist(&sprite[ps[screenpeek].i], &sprite[i]) < 2048)
            xyzmirror(sprite[i].owner, sprite[i].picnum);
    } else
        hittype[i].temp_data[0]++;
}

void animatewalls(void)
{
    long i, p, t;

    /* Only masked force fields animate in EPB. */
    for (p = 0; p < numanimwalls; p++) {
        i = animwall[p].wallnum;
        if (!(wall[i].cstat & 16))
            continue;
        switch (wall[i].overpicnum) {
        case W_FORCEFIELD:
        case W_FORCEFIELD + 1:
        case W_FORCEFIELD + 2:
            break;
        default:
            continue;
        }
        t = animwall[p].tag;
        /* The original rechecks the low flags after selecting the type. */
        if (wall[i].cstat & 254) {
            wall[i].xpanning -= t >> 10;
            wall[i].ypanning -= t >> 10;

            if (wall[i].extra == 1) {
                wall[i].extra = 0;
                animwall[p].tag = 0;
            } else
                animwall[p].tag += 128;

            if (animwall[p].tag < (128 << 4)) {
                if (animwall[p].tag & 128)
                    wall[i].overpicnum = W_FORCEFIELD;
                else
                    wall[i].overpicnum = W_FORCEFIELD + 1;
            } else if ((krand() & 255) < 32)
                animwall[p].tag = 128 << (krand() & 3);
            else
                wall[i].overpicnum = W_FORCEFIELD + 1;
        }
    }
}

char activatewarpelevators(short origin, short direction)
{
    short i, origin_sector;

    /* First find a usable destination. A successful move updates every
     * effector with the same hitag. */
    origin_sector = sprite[origin].sectnum;

    i = headspritestat[3];
    while (i >= 0) {
        if (sprite[i].lotag == 17 && sprite[i].hitag == sprite[origin].hitag &&
            (klabs((unsigned long)sector[origin_sector].floorz - hittype[origin].temp_data[2]) >
                 sprite[i].yvel ||
             sector[sprite[i].sectnum].hitag == sector[origin_sector].hitag - direction))
            break;
        i = nextspritestat[i];
    }

    if (i == -1)
        return 1;

    if (direction == 0)
        play_sprite_sound(ELEVATOR_OFF, origin);
    else
        play_sprite_sound(ELEVATOR_ON, origin);

    i = headspritestat[3];
    while (i >= 0) {
        if (sprite[i].lotag == 17 && sprite[i].hitag == sprite[origin].hitag) {
            hittype[i].temp_data[0] = direction;
            hittype[i].temp_data[1] = direction;
        }
        i = nextspritestat[i];
    }
    return 0;
}

/* Re-read point2 after each animation call. */
#define NEXT_WALL(i) wall[wall[i].point2]
#define MIDPOINT(a, b) ((long)((unsigned long)(a) + (b)) >> 1)

/* Doors use the lower 14 bits for their type, 0x4000 for the lock,
 * and 0x8000 for the direction. Map records must supply the expected
 * effectors and connected sectors. Distances and goals wrap at 32 bits. */
void operatesectors(short sector_id, short source)
{
    long j, l, q, first, last;
    short i;
    sectortype *s = &sector[sector_id];

    switch (s->lotag & 0x3fff) {
    case 30:
        j = sector[sector_id].hitag;
        if (hittype[j].tempang == 0 || hittype[j].tempang == 256)
            callsound(sector_id, source);
        if (sprite[j].extra == 1)
            sprite[j].extra = 3;
        else
            sprite[j].extra = 1;
        break;

    case 31:
        j = sector[sector_id].hitag;
        if (hittype[j].temp_data[4] == 0)
            hittype[j].temp_data[4] = 1;

        callsound(sector_id, source);
        break;

    case 26:
        /* A split door combines vertical and horizontal movement. The first
         * callsound consumes the latch. Preserve higher flags after each step. */
        i = getanimationgoal(&s->ceilingz);
        if (i == -1) {
            haltsoundhack = 1;
            s->lotag &= 0xff00;
            s->lotag |= 22;
            operatesectors(sector_id, source);
            s->lotag &= 0xff00;
            s->lotag |= 9;
            operatesectors(sector_id, source);
            s->lotag &= 0xff00;
            s->lotag |= 26;
        }
        return;

    case 9:
        /* Sliding panels need two vertices on axes through the centroid.
         * EPB keeps the first and last hits, including coincident ones. */
        {
            long center_x, center_y, dx, dy, speed;
            long edges[2];

            first = s->wallptr;
            last = first + s->wallnum - 1;

            speed = s->extra >> 4;

            center_x = 0L, center_y = 0L;
            for (i = first; i <= last; i++) {
                center_x += (unsigned long)wall[i].x;
                center_y += (unsigned long)wall[i].y;
            }
            center_x /= (last - first + 1);
            center_y /= (last - first + 1);

            edges[0] = -1;
            edges[1] = -1;
            for (i = first; i <= last; i++)
                if ((wall[i].x == center_x) || (wall[i].y == center_y)) {
                    if (edges[0] == -1)
                        edges[0] = i;
                    else
                        edges[1] = i;
                }

            for (j = 0; j < 2; j++) {
                if ((wall[edges[j]].x == center_x) && (wall[edges[j]].y == center_y)) {

                    i = edges[j] - 1;
                    if (i < first)
                        i = last;
                    dx = MIDPOINT(wall[i].x, NEXT_WALL(edges[j]).x) -
                         (unsigned long)wall[edges[j]].x;
                    dy = MIDPOINT(wall[i].y, NEXT_WALL(edges[j]).y) -
                         (unsigned long)wall[edges[j]].y;
                    if (dx != 0) {
                        dx = wall[NEXT_WALL(edges[j]).point2].x;
                        dx -= (unsigned long)NEXT_WALL(edges[j]).x;
                        setanimation(sector_id, &wall[edges[j]].x,
                                     wall[edges[j]].x + (unsigned long)dx, speed);
                        setanimation(sector_id, &wall[i].x, wall[i].x + (unsigned long)dx, speed);
                        setanimation(sector_id, &NEXT_WALL(edges[j]).x,
                                     NEXT_WALL(edges[j]).x + (unsigned long)dx, speed);
                        callsound(sector_id, source);
                    } else if (dy != 0) {
                        dy = wall[NEXT_WALL(edges[j]).point2].y;
                        dy -= (unsigned long)NEXT_WALL(edges[j]).y;
                        setanimation(sector_id, &wall[edges[j]].y,
                                     wall[edges[j]].y + (unsigned long)dy, speed);
                        setanimation(sector_id, &wall[i].y, wall[i].y + (unsigned long)dy, speed);
                        setanimation(sector_id, &NEXT_WALL(edges[j]).y,
                                     NEXT_WALL(edges[j]).y + (unsigned long)dy, speed);
                        callsound(sector_id, source);
                    }
                } else {
                    i = edges[j] - 1;
                    if (i < first)
                        i = last;
                    dx = MIDPOINT(wall[i].x, NEXT_WALL(edges[j]).x) -
                         (unsigned long)wall[edges[j]].x;
                    dy = MIDPOINT(wall[i].y, NEXT_WALL(edges[j]).y) -
                         (unsigned long)wall[edges[j]].y;
                    if (dx != 0) {
                        setanimation(sector_id, &wall[edges[j]].x, center_x, speed);
                        setanimation(sector_id, &wall[i].x, center_x + (unsigned long)dx, speed);
                        setanimation(sector_id, &NEXT_WALL(edges[j]).x,
                                     center_x + (unsigned long)dx, speed);
                        callsound(sector_id, source);
                    } else if (dy != 0) {
                        setanimation(sector_id, &wall[edges[j]].y, center_y, speed);
                        setanimation(sector_id, &wall[i].y, center_y + (unsigned long)dy, speed);
                        setanimation(sector_id, &NEXT_WALL(edges[j]).y,
                                     center_y + (unsigned long)dy, speed);
                        callsound(sector_id, source);
                    }
                }
            }
        }
        return;

    case 15:
        /* The first direction can succeed and still be reversed.
         * Preserve the repeated activation calls and their sound effects. */

        if (sprite[source].picnum != APLAYER)
            return;

        i = headspritesect[sector_id];
        while (i >= 0) {
            if (sprite[i].picnum == SECTOREFFECTOR && sprite[i].lotag == 17)
                break;
            i = nextspritesect[i];
        }

        if (sprite[source].sectnum == sector_id) {
            if (activatewarpelevators(i, -1))
                activatewarpelevators(i, 1);
            else if (activatewarpelevators(i, 1))
                activatewarpelevators(i, -1);
            return;
        } else {
            if (s->floorz > sprite[i].z)
                activatewarpelevators(i, -1);
            else
                activatewarpelevators(i, 1);
        }

        return;

    case 16: /* Floor only */
    case 17:
        i = getanimationgoal(&s->floorz);

        if (i == -1) {
            i = nextsectorneighborz(sector_id, s->floorz, 1, 1);
            if (i == -1) {
                i = nextsectorneighborz(sector_id, s->floorz, 1, -1);
                if (i == -1)
                    return;
                j = sector[i].floorz;
                setanimation(sector_id, &s->floorz, j, s->extra);
            } else {
                j = sector[i].floorz;
                setanimation(sector_id, &s->floorz, j, s->extra);
            }
            callsound(sector_id, source);
        }

        return;

    case 18: /* Keep the room height */
    case 19:
        i = getanimationgoal(&s->floorz);

        if (i == -1) {
            i = nextsectorneighborz(sector_id, s->floorz, 1, -1);
            if (i == -1)
                i = nextsectorneighborz(sector_id, s->floorz, 1, 1);
            if (i == -1)
                return;
            j = sector[i].floorz;
            q = s->extra;
            l = s->ceilingz - (unsigned long)s->floorz;
            setanimation(sector_id, &s->floorz, j, q);
            setanimation(sector_id, &s->ceilingz, j + (unsigned long)l, q);
            callsound(sector_id, source);
        }
        return;

    case 29: /* Reverse the linked ceiling effectors. */
        if (s->lotag & 0x8000)
            j = sector[nextsectorneighborz(sector_id, s->ceilingz, 1, 1)].floorz;
        else
            j = sector[nextsectorneighborz(sector_id, s->ceilingz, -1, -1)].ceilingz;

        i = headspritestat[3];
        while (i >= 0) {
            if ((sprite[i].lotag == 22) && (sprite[i].hitag == s->hitag)) {
                sector[sprite[i].sectnum].extra = -sector[sprite[i].sectnum].extra;

                hittype[i].temp_data[0] = sector_id;
                hittype[i].temp_data[1] = 1;
            }
            i = nextspritestat[i];
        }

        s->lotag ^= 0x8000;

        setanimation(sector_id, &s->ceilingz, j, s->extra);

        callsound(sector_id, source);

        return;

    case 20: /* An isolated ceiling retries in the closing direction. */
    retry_ceiling:
        if (s->lotag & 0x8000) {
            i = headspritesect[sector_id];
            while (i >= 0) {
                if (sprite[i].statnum == 3 && sprite[i].lotag == 9) {
                    j = sprite[i].z;
                    break;
                }
                i = nextspritesect[i];
            }
            if (i == -1)
                j = s->floorz;
        } else {
            j = nextsectorneighborz(sector_id, s->ceilingz, -1, -1);

            if (j >= 0)
                j = sector[j].ceilingz;
            else {
                s->lotag |= 0x8000;
                goto retry_ceiling;
            }
        }

        s->lotag ^= 0x8000;

        setanimation(sector_id, &s->ceilingz, j, s->extra);
        callsound(sector_id, source);

        return;

    case 21:
        /* While moving, test the sector index but write the animation index.
         * This does not recompute the velocity or toggle the open bit. */
        i = getanimationgoal(&s->floorz);
        if (i >= 0) {
            if (animategoal[sector_id] == s->ceilingz)
                animategoal[i] = sector[nextsectorneighborz(sector_id, s->ceilingz, 1, 1)].floorz;
            else
                animategoal[i] = s->ceilingz;
            /* Retain the final read and assignments in case 22. Removing
             * these unused results changes Watcom's register allocation. */
            j = animategoal[i];
        } else {
            if (s->ceilingz == s->floorz)
                j = sector[nextsectorneighborz(sector_id, s->ceilingz, 1, 1)].floorz;
            else
                j = s->ceilingz;

            s->lotag ^= 0x8000;

            if (setanimation(sector_id, &s->floorz, j, s->extra) >= 0)
                callsound(sector_id, source);
        }
        return;

    case 22:
        if (s->lotag & 0x8000) {
            q = MIDPOINT(s->ceilingz, s->floorz);
            j = setanimation(sector_id, &s->floorz, q, s->extra);
            j = setanimation(sector_id, &s->ceilingz, q, s->extra);
        } else {
            q = sector[nextsectorneighborz(sector_id, s->floorz, 1, 1)].floorz;
            j = setanimation(sector_id, &s->floorz, q, s->extra);
            q = sector[nextsectorneighborz(sector_id, s->ceilingz, -1, -1)].ceilingz;
            j = setanimation(sector_id, &s->ceilingz, q, s->extra);
        }

        s->lotag ^= 0x8000;

        callsound(sector_id, source);

        return;

    case 23:
        /* A swinging door must have an idle effector in this sector.
         * Move its matching group and emit one sound for the first. */

        j = -1;
        q = 0;

        i = headspritestat[3];
        while (i >= 0) {
            if (sprite[i].lotag == 11 && sprite[i].sectnum == sector_id &&
                !hittype[i].temp_data[4]) {
                j = i;
                break;
            }
            i = nextspritestat[i];
        }

        l = sector[sprite[i].sectnum].lotag & 0x8000;

        if (j >= 0) {
            i = headspritestat[3];
            while (i >= 0) {
                if (l == (sector[sprite[i].sectnum].lotag & 0x8000) && sprite[i].lotag == 11 &&
                    sprite[j].hitag == sprite[i].hitag && !hittype[i].temp_data[4]) {
                    if (sector[sprite[i].sectnum].lotag & 0x8000)
                        sector[sprite[i].sectnum].lotag &= 0x7fff;
                    else
                        sector[sprite[i].sectnum].lotag |= 0x8000;
                    hittype[i].temp_data[4] = 1;
                    hittype[i].temp_data[3] = 0UL - hittype[i].temp_data[3];
                    if (q == 0) {
                        callsound(sector_id, i);
                        q = 1;
                    }
                }
                i = nextspritestat[i];
            }
        }
        return;

    case 25: /* Subway doors sound twice when already in motion. */
        j = headspritestat[3];
        while (j >= 0) {
            if ((sprite[j].lotag) == 15 && sprite[j].sectnum == sector_id)
                break;
            j = nextspritestat[j];
        }

        if (j < 0)
            return;

        i = headspritestat[3];
        while (i >= 0) {
            if (sprite[i].hitag == sprite[j].hitag) {
                if (sprite[i].lotag == 15) {
                    sector[sprite[i].sectnum].lotag ^= 0x8000;
                    sprite[i].ang += 1024;
                    if (hittype[i].temp_data[4])
                        callsound(sprite[i].sectnum, i);
                    callsound(sprite[i].sectnum, i);
                    if (sector[sprite[i].sectnum].lotag & 0x8000)
                        hittype[i].temp_data[4] = 1;
                    else
                        hittype[i].temp_data[4] = 2;
                }
            }
            i = nextspritestat[i];
        }
        return;

    case 27: /* Extension bridge */
        j = headspritestat[3];
        while (j >= 0) {
            if ((sprite[j].lotag & 0xff) == 20 && sprite[j].sectnum == sector_id) {

                sector[sector_id].lotag ^= 0x8000;
                if (sector[sector_id].lotag & 0x8000)
                    hittype[j].temp_data[0] = 1;
                else
                    hittype[j].temp_data[0] = 2;
                callsound(sector_id, source);
                break;
            }
            j = nextspritestat[j];
        }
        return;

    case 28: /* The local effector supplies the group tag. */
        j = headspritesect[sector_id];
        while (j >= 0) {
            if (sprite[j].statnum == 3 && (sprite[j].lotag & 0xff) == 21)
                break;
            j = nextspritesect[j];
        }

        j = sprite[j].hitag;

        l = headspritestat[3];
        while (l >= 0) {
            if ((sprite[l].lotag & 0xff) == 21 && !hittype[l].temp_data[0] &&
                (sprite[l].hitag) == j)
                hittype[l].temp_data[0] = 1;
            l = nextspritestat[l];
        }
        callsound(sector_id, source);

        return;
    }
}

void operaterespawns(short tag)
{
    short i, j, next;

    i = headspritestat[11];
    while (i >= 0) {
        /* Save the link before spawn can change the list. */
        next = nextspritestat[i];
        if (sprite[i].lotag == tag)
            switch (sprite[i].picnum) {
            case RESPAWN:
                if (badguypic(sprite[i].hitag) && monsters_off)
                    break;

                j = spawn(i, TRANSPORTERSTAR);
                sprite[j].z += -(32UL << 8);

                sprite[i].extra = 54;
                break;
            }
        i = next;
    }
}

void operateactivators(short tag, short player)
{
    short i, j, sound_tag, *p;
    walltype *wal;

    for (i = numcyclers - 1; i >= 0; i--) {
        p = &cyclers[i][0];

        if (p[4] == tag) {
            p[5] = !p[5];

            sector[p[0]].floorshade = sector[p[0]].ceilingshade = p[3];
            wal = &wall[sector[p[0]].wallptr];
            for (j = sector[p[0]].wallnum; j > 0; j--, wal++)
                wal->shade = p[3];
        }
    }

    i = headspritestat[8];
    sound_tag = -1;
    while (i >= 0) {
        if (sprite[i].lotag == tag) {
            if (sprite[i].picnum == ACTIVATORLOCKED) {
                if (sector[sprite[i].sectnum].lotag & 0x4000)
                    sector[sprite[i].sectnum].lotag &= 0xbfff;
                else
                    sector[sprite[i].sectnum].lotag |= 0x4000;

                if (player >= 0) {
                    if (sector[sprite[i].sectnum].lotag & 0x4000)
                        FTA(4, &ps[player]);
                    else
                        FTA(8, &ps[player]);
                }
            } else {
                switch (sprite[i].hitag) {
                case 0:
                    break;
                case 1:
                    if (sector[sprite[i].sectnum].floorz != sector[sprite[i].sectnum].ceilingz) {
                        i = nextspritestat[i];
                        continue;
                    }
                    break;
                case 2:
                    if (sector[sprite[i].sectnum].floorz == sector[sprite[i].sectnum].ceilingz) {
                        i = nextspritestat[i];
                        continue;
                    }
                    break;
                }

                if (sector[sprite[i].sectnum].lotag < 3) {
                    j = headspritesect[sprite[i].sectnum];
                    while (j >= 0) {
                        if (sprite[j].statnum == 3)
                            switch (sprite[j].lotag) {
                            case 36:
                            case 31:
                            case 32:
                            case 18:
                                hittype[j].temp_data[0] = 1UL - hittype[j].temp_data[0];
                                callsound(sprite[i].sectnum, j);
                                break;
                            }
                        j = nextspritesect[j];
                    }
                }

                if (sound_tag == -1 && (sector[sprite[i].sectnum].lotag & 0xff) == 22)
                    sound_tag = callsound(sprite[i].sectnum, i);

                operatesectors(sprite[i].sectnum, i);
            }
        }
        i = nextspritestat[i];
    }

    operaterespawns(tag);
}

void operatemasterswitches(short tag)
{
    short i;

    i = headspritestat[6];
    while (i >= 0) {
        if (sprite[i].picnum == MASTERSWITCH && sprite[i].lotag == tag && sprite[i].yvel == 0)
            sprite[i].yvel = 1;
        i = nextspritestat[i];
    }
}

void operateforcefields(short source, short tag)
{
    short i, p;

    /* Start at the count itself, one entry past the animatewalls scan. */
    for (p = numanimwalls; p >= 0; p--) {
        i = animwall[p].wallnum;

        if (tag != wall[i].lotag && tag != -1)
            continue;
        switch (wall[i].overpicnum) {
        case W_FORCEFIELD:
        case W_FORCEFIELD + 1:
        case W_FORCEFIELD + 2:
        case BIGFORCE:

            animwall[p].tag = 0;

            if (wall[i].cstat) {
                wall[i].cstat = 0;

                if (source >= 0 && sprite[source].picnum == SECTOREFFECTOR &&
                    sprite[source].lotag == 30)
                    wall[i].lotag = 0;
            } else
                wall[i].cstat = 85;
            break;
        }
    }
}

#define MAXSPRITES 4096
#define MAXWALLS 8192
#define MODE_EOL 8

#define VENT_BUST 18
#define GLASS_BREAKING 19
#define GLASS_HEAVYBREAK 20
#define SOMETHINGHITFORCE 35
#define SWITCH_ON 76
#define END_OF_LEVEL_WARN 83
#define DUKE_LONGTERM_PAIN 211
#define ALIEN_SWITCH1 272

#define ACTIVATOR 2
#define HEAVYHBOMB 26
#define MIRRORBROKE 70
#define TECHLIGHT2 120
#define TECHLIGHTBUST2 121
#define TECHLIGHT4 122
#define TECHLIGHTBUST4 123
#define WALLLIGHT4 124
#define WALLLIGHTBUST4 125
#define ACCESSSWITCH 130
#define SLOTDOOR 132
#define LIGHTSWITCH 134
#define SPACEDOORSWITCH 136
#define SPACELIGHTSWITCH 138
#define FRANKENSTINESWITCH 140
#define MULTISWITCH 146
#define DIPSWITCH 162
#define DIPSWITCH2 164
#define TECHSWITCH 166
#define DIPSWITCH3 168
#define ACCESSSWITCH2 170
#define W_TECHWALL1 293
#define W_TECHWALL2 297
#define W_TECHWALL3 301
#define W_TECHWALL4 305
#define W_TECHWALL16 307
#define FANSPRITE 407
#define FANSPRITEBROKE 411
#define GLASS 503
#define GLASS2 504
#define STAINGLASS1 510
#define MIRROR 560
#define WALLLIGHT3 701
#define WALLLIGHTBUST3 702
#define WALLLIGHT1 703
#define WALLLIGHTBUST1 704
#define WALLLIGHT2 705
#define WALLLIGHTBUST2 706
#define LIGHTSWITCH2 712
#define OJ 806
#define POWERSWITCH1 860
#define LOCKSWITCH1 862
#define POWERSWITCH2 864
#define CACTUS 911
#define HYDRENT 981
#define HANDSWITCH 1111
#define PULLSWITCH 1122
#define ALIENSWITCH 1142
#define VENDMACHINE 1212
#define COLAMACHINE 1215
#define FEMPIC2 1289
#define FEMPIC3 1298
#define FORCERIPPLE 1671
#define CHAINGUN 2536
#define BORNTOBEWILDSCREEN 3370
#define W_TECHWALL5 4134
#define W_TECHWALL6 4136
#define W_TECHWALL7 4138
#define W_TECHWALL8 4140
#define W_TECHWALL9 4142
#define W_MILKSHELF 4181

extern long level_number, volume_number, m_level_number;
extern short from_bonus, numwalls;
extern int play_xyz(short, short, long, long, long);
extern void lotsofglass(short, short, short);
extern void updatesector(long, long, short *);
extern void lotsofcolourglass(short, short, short);
extern void ceilingglass(short, short, short);

char checkhitswitch(short player, long index, char switch_type)
{
    char switch_pal;
    short i, x, lotag, hitag, picnum, correct_dips, num_dips;
    long sx, sy;

    if (index < 0)
        return 0;

    /* A pressed DIP counts as a match. Only the other linked
     * switches must already have their requested states. */
    correct_dips = 1;
    num_dips = 0;

    if (switch_type == 1) {
        lotag = sprite[index].lotag;
        if (lotag == 0)
            return 0;
        hitag = sprite[index].hitag;
        sx = sprite[index].x;
        sy = sprite[index].y;
        picnum = sprite[index].picnum;
        switch_pal = sprite[index].pal;
    } else {
        lotag = wall[index].lotag;
        if (lotag == 0)
            return 0;
        hitag = wall[index].hitag;
        sx = wall[index].x;
        sy = wall[index].y;
        picnum = wall[index].picnum;
        switch_pal = wall[index].pal;
    }

    switch (picnum) {
    case DIPSWITCH:
    case DIPSWITCH + 1:
    case TECHSWITCH:
    case TECHSWITCH + 1:
    case ALIENSWITCH:
    case ALIENSWITCH + 1:
        break;
    case ACCESSSWITCH:
    case ACCESSSWITCH2:
        /* The first use starts the access animation. Its later callback
         * reaches the motion test with access_incs set. */
        if (ps[player].access_incs == 0) {
            if (switch_pal == 0) {
                if (ps[player].got_access & 1)
                    ps[player].access_incs = 1;
                else
                    FTA(70, &ps[player]);
            } else if (switch_pal == 21) {
                if (ps[player].got_access & 2)
                    ps[player].access_incs = 1;
                else
                    FTA(71, &ps[player]);
            } else if (switch_pal == 23) {
                if (ps[player].got_access & 4)
                    ps[player].access_incs = 1;
                else
                    FTA(72, &ps[player]);
            }

            if (ps[player].access_incs == 1) {
                if (switch_type == 0)
                    ps[player].access_wallnum = index;
                else
                    ps[player].access_spritenum = index;
            }

            return 0;
        }
        /* Fall through after the access animation. */
    case DIPSWITCH2:
    case DIPSWITCH2 + 1:
    case DIPSWITCH3:
    case DIPSWITCH3 + 1:
    case MULTISWITCH:
    case MULTISWITCH + 1:
    case MULTISWITCH + 2:
    case MULTISWITCH + 3:
    case PULLSWITCH:
    case PULLSWITCH + 1:
    case HANDSWITCH:
    case HANDSWITCH + 1:
    case SLOTDOOR:
    case SLOTDOOR + 1:
    case LIGHTSWITCH:
    case LIGHTSWITCH + 1:
    case SPACELIGHTSWITCH:
    case SPACELIGHTSWITCH + 1:
    case SPACEDOORSWITCH:
    case SPACEDOORSWITCH + 1:
    case FRANKENSTINESWITCH:
    case FRANKENSTINESWITCH + 1:
    case LIGHTSWITCH2:
    case LIGHTSWITCH2 + 1:
    case POWERSWITCH1:
    case POWERSWITCH1 + 1:
    case LOCKSWITCH1:
    case LOCKSWITCH1 + 1:
    case POWERSWITCH2:
    case POWERSWITCH2 + 1:
        if (check_activator_motion(lotag))
            return 0;
        break;
    default:
        if (isadoorwall(picnum) == 0)
            return 0;
        break;
    }

    i = headspritestat[0];
    while (i >= 0) {
        if (lotag == sprite[i].lotag)
            switch (sprite[i].picnum) {
            case DIPSWITCH:
            case TECHSWITCH:
            case ALIENSWITCH:
                if (switch_type == 1 && index == i)
                    sprite[i].picnum++;
                else if (sprite[i].hitag == 0)
                    correct_dips++;
                num_dips++;
                break;
            case TECHSWITCH + 1:
            case DIPSWITCH + 1:
            case ALIENSWITCH + 1:
                if (switch_type == 1 && index == i)
                    sprite[i].picnum--;
                else if (sprite[i].hitag == 1)
                    correct_dips++;
                num_dips++;
                break;
            case MULTISWITCH:
            case MULTISWITCH + 1:
            case MULTISWITCH + 2:
            case MULTISWITCH + 3:
                sprite[i].picnum++;
                if (sprite[i].picnum > (MULTISWITCH + 3))
                    sprite[i].picnum = MULTISWITCH;
                break;
            case ACCESSSWITCH:
            case ACCESSSWITCH2:
            case SLOTDOOR:
            case LIGHTSWITCH:
            case SPACELIGHTSWITCH:
            case SPACEDOORSWITCH:
            case FRANKENSTINESWITCH:
            case LIGHTSWITCH2:
            case POWERSWITCH1:
            case LOCKSWITCH1:
            case POWERSWITCH2:
            case HANDSWITCH:
            case PULLSWITCH:
            case DIPSWITCH2:
            case DIPSWITCH3:
                sprite[i].picnum++;
                break;
            case PULLSWITCH + 1:
            case HANDSWITCH + 1:
            case LIGHTSWITCH2 + 1:
            case POWERSWITCH1 + 1:
            case LOCKSWITCH1 + 1:
            case POWERSWITCH2 + 1:
            case SLOTDOOR + 1:
            case LIGHTSWITCH + 1:
            case SPACELIGHTSWITCH + 1:
            case SPACEDOORSWITCH + 1:
            case FRANKENSTINESWITCH + 1:
            case DIPSWITCH2 + 1:
            case DIPSWITCH3 + 1:
                sprite[i].picnum--;
                break;
            }
        i = nextspritestat[i];
    }

    for (i = 0; i < numwalls; i++) {
        x = i;
        if (lotag == wall[x].lotag)
            switch (wall[x].picnum) {
            case DIPSWITCH:
            case TECHSWITCH:
            case ALIENSWITCH:
                if (switch_type == 0 && i == index)
                    wall[x].picnum++;
                else if (wall[x].hitag == 0)
                    correct_dips++;
                num_dips++;
                break;
            case DIPSWITCH + 1:
            case TECHSWITCH + 1:
            case ALIENSWITCH + 1:
                if (switch_type == 0 && i == index)
                    wall[x].picnum--;
                else if (wall[x].hitag == 1)
                    correct_dips++;
                num_dips++;
                break;
            case MULTISWITCH:
            case MULTISWITCH + 1:
            case MULTISWITCH + 2:
            case MULTISWITCH + 3:
                wall[x].picnum++;
                if (wall[x].picnum > (MULTISWITCH + 3))
                    wall[x].picnum = MULTISWITCH;
                break;
            case ACCESSSWITCH:
            case ACCESSSWITCH2:
            case SLOTDOOR:
            case LIGHTSWITCH:
            case SPACELIGHTSWITCH:
            case SPACEDOORSWITCH:
            case LIGHTSWITCH2:
            case POWERSWITCH1:
            case LOCKSWITCH1:
            case POWERSWITCH2:
            case PULLSWITCH:
            case HANDSWITCH:
            case DIPSWITCH2:
            case DIPSWITCH3:
                wall[x].picnum++;
                break;
            case HANDSWITCH + 1:
            case PULLSWITCH + 1:
            case LIGHTSWITCH2 + 1:
            case POWERSWITCH1 + 1:
            case LOCKSWITCH1 + 1:
            case POWERSWITCH2 + 1:
            case SLOTDOOR + 1:
            case LIGHTSWITCH + 1:
            case SPACELIGHTSWITCH + 1:
            case SPACEDOORSWITCH + 1:
            case DIPSWITCH2 + 1:
            case DIPSWITCH3 + 1:
                wall[x].picnum--;
                break;
            }
    }

    /* The exit tag changes the local player, even for a remote user. */
    if (lotag == (short)0xffff) {
        ps[myconnectindex].gm = MODE_EOL;
        if (from_bonus) {
            level_number = from_bonus;
            m_level_number = level_number;
            from_bonus = 0;
        } else {
            level_number += 1UL;
            if ((volume_number && level_number > 10) || (volume_number == 0 && level_number > 5))
                level_number = 0;
            m_level_number = level_number;
        }
        return 1;
    }

    /* Door walls pass through the same activation chain as switches. */
    switch (picnum) {
    default:
        if (isadoorwall(picnum) == 0)
            break;
    case DIPSWITCH:
    case DIPSWITCH + 1:
    case TECHSWITCH:
    case TECHSWITCH + 1:
    case ALIENSWITCH:
    case ALIENSWITCH + 1:
        if (picnum == DIPSWITCH || picnum == DIPSWITCH + 1 || picnum == ALIENSWITCH ||
            picnum == ALIENSWITCH + 1 || picnum == TECHSWITCH || picnum == TECHSWITCH + 1) {
            if (picnum == ALIENSWITCH || picnum == ALIENSWITCH + 1) {
                if (switch_type == 1)
                    play_xyz(ALIEN_SWITCH1, (short)index, sx, sy, ps[player].posz);
                else
                    play_xyz(ALIEN_SWITCH1, ps[player].i, sx, sy, ps[player].posz);
            } else {
                if (switch_type == 1)
                    play_xyz(SWITCH_ON, (short)index, sx, sy, ps[player].posz);
                else
                    play_xyz(SWITCH_ON, ps[player].i, sx, sy, ps[player].posz);
            }
            /* A wrong combination has already toggled the tile. */
            if (num_dips != correct_dips)
                break;
            play_xyz(END_OF_LEVEL_WARN, ps[player].i, sx, sy, ps[player].posz);
        }
    case DIPSWITCH2:
    case DIPSWITCH2 + 1:
    case DIPSWITCH3:
    case DIPSWITCH3 + 1:
    case MULTISWITCH:
    case MULTISWITCH + 1:
    case MULTISWITCH + 2:
    case MULTISWITCH + 3:
    case ACCESSSWITCH:
    case ACCESSSWITCH2:
    case SLOTDOOR:
    case SLOTDOOR + 1:
    case LIGHTSWITCH:
    case LIGHTSWITCH + 1:
    case SPACELIGHTSWITCH:
    case SPACELIGHTSWITCH + 1:
    case SPACEDOORSWITCH:
    case SPACEDOORSWITCH + 1:
    case FRANKENSTINESWITCH:
    case FRANKENSTINESWITCH + 1:
    case LIGHTSWITCH2:
    case LIGHTSWITCH2 + 1:
    case POWERSWITCH1:
    case POWERSWITCH1 + 1:
    case LOCKSWITCH1:
    case LOCKSWITCH1 + 1:
    case POWERSWITCH2:
    case POWERSWITCH2 + 1:
    case HANDSWITCH:
    case HANDSWITCH + 1:
    case PULLSWITCH:
    case PULLSWITCH + 1:

        if (picnum == MULTISWITCH || picnum == (MULTISWITCH + 1) || picnum == (MULTISWITCH + 2) ||
            picnum == (MULTISWITCH + 3))
            lotag += picnum - MULTISWITCH;

        x = headspritestat[3];
        while (x >= 0) {
            if (sprite[x].hitag == lotag) {
                switch (sprite[x].lotag) {
                case 12:
                    sector[sprite[x].sectnum].floorpal = 0;
                    hittype[x].temp_data[0] += 1UL;
                    if (hittype[x].temp_data[0] == 2)
                        hittype[x].temp_data[0] += 1UL;

                    break;
                case 24:
                case 34:
                case 25:
                    hittype[x].temp_data[4] = !hittype[x].temp_data[4];
                    if (hittype[x].temp_data[4])
                        FTA(15, &ps[player]);
                    else
                        FTA(2, &ps[player]);
                    break;
                case 21:
                    FTA(2, &ps[screenpeek]);
                    break;
                }
            }
            x = nextspritestat[x];
        }

        operateactivators(lotag, player);
        operateforcefields(ps[player].i, lotag);
        operatemasterswitches(lotag);

        if (picnum == DIPSWITCH || picnum == DIPSWITCH + 1 || picnum == ALIENSWITCH ||
            picnum == ALIENSWITCH + 1 || picnum == TECHSWITCH || picnum == TECHSWITCH + 1)
            return 1;

        if (hitag == 0 && isadoorwall(picnum) == 0) {
            if (switch_type == 1)
                play_xyz(SWITCH_ON, (short)index, sx, sy, ps[player].posz);
            else
                play_xyz(SWITCH_ON, ps[player].i, sx, sy, ps[player].posz);
        } else if (hitag != 0) {
            if (switch_type == 1 && (soundm[hitag] & 4) == 0)
                play_xyz(hitag, (short)index, sx, sy, ps[player].posz);
            else
                play_sprite_sound(hitag, ps[player].i);
        }

        return 1;
    }
    return 0;
}

void activatebysector(short sect, short j)
{
    short i, activated;

    activated = 0;

    i = headspritesect[sect];
    while (i >= 0) {
        if (sprite[i].picnum == ACTIVATOR) {
            operateactivators(sprite[i].lotag, -1);
            activated = 1;
        }
        i = nextspritesect[i];
    }

    /* A sector with activators never invokes the direct fallback. */
    if (activated == 0)
        operatesectors(sect, j);
}

void breakwall(short tile, short source, short wall_id)
{
    wall[wall_id].picnum = tile;
    play_sprite_sound(VENT_BUST, source);
    play_sprite_sound(GLASS_HEAVYBREAK, source);
    lotsofglass(source, wall_id, 10);
}

void checkhitwall(short source, short wall_id, long x, long y, long z, short weapon)
{
    short i, sector_id = -1;
    walltype *wal = &wall[wall_id];

    if (wal->overpicnum == MIRROR) {
        switch (weapon) {
        case HEAVYHBOMB:
        case RADIUSEXPLOSION:
        case RPG:
        case HYDRENT:
        case SEENINE:
        case OOZFILTER:
        case EXPLODINGBARREL:
            lotsofglass(source, wall_id, 70);
            wal->cstat &= ~16;
            wal->overpicnum = MIRRORBROKE;
            play_sprite_sound(GLASS_HEAVYBREAK, source);
            return;
        }
    }

    /* A masked surface needs a nonzero opening beyond it. The
     * original accepts inverted spans and compares Z only to the floor. */
    if (((wal->cstat & 16) || wal->overpicnum == BIGFORCE) && wal->nextsector >= 0 &&
        sector[wal->nextsector].floorz > z &&
        sector[wal->nextsector].floorz - (unsigned long)sector[wal->nextsector].ceilingz) {
        switch (wal->overpicnum) {
        case W_FORCEFIELD:
        case W_FORCEFIELD + 1:
        case W_FORCEFIELD + 2:
            wal->extra = 1;
            /* Fall through. Only small fields signal animatewalls. */
        case BIGFORCE:
            updatesector(x, y, &sector_id);
            if (sector_id < 0)
                return;

            if (weapon == -1)
                i = EGS(sector_id, x, y, z, FORCERIPPLE, -127, 8, 8, 0, 0, 0, source, 5);
            else if (weapon == CHAINGUN)
                i = EGS(sector_id, x, y, z, FORCERIPPLE, -127, 16 + sprite[source].xrepeat,
                        16 + sprite[source].yrepeat, 0, 0, 0, source, 5);
            else
                i = EGS(sector_id, x, y, z, FORCERIPPLE, -127, 32, 32, 0, 0, 0, source, 5);

            sprite[i].cstat |= 0x92;
            sprite[i].ang = getangle(wal->x - (unsigned long)wall[wal->point2].x,
                                     wal->y - (unsigned long)wall[wal->point2].y) -
                            512;

            play_sprite_sound(SOMETHINGHITFORCE, i);

            return;

        case FANSPRITE:
            wal->overpicnum = FANSPRITEBROKE;
            wal->cstat &= ~65;
            if (wal->nextwall >= 0) {
                wall[wal->nextwall].overpicnum = FANSPRITEBROKE;
                wall[wal->nextwall].cstat &= ~65;
            }
            play_sprite_sound(VENT_BUST, source);
            play_sprite_sound(GLASS_BREAKING, source);
            return;

        case GLASS:
            updatesector(x, y, &sector_id);
            if (sector_id < 0)
                return;
            wal->overpicnum = GLASS2;
            lotsofglass(source, wall_id, 10);
            wal->cstat = 0;

            if (wal->nextwall >= 0)
                wall[wal->nextwall].cstat = 0;

            i = EGS(sector_id, x, y, z, SECTOREFFECTOR, 0, 0, 0, ps[0].ang, 0, 0, source, 3);
            sprite[i].lotag = 128;
            hittype[i].temp_data[1] = 5;
            hittype[i].temp_data[2] = wall_id;
            play_sprite_sound(GLASS_BREAKING, i);
            return;
        case STAINGLASS1:
            updatesector(x, y, &sector_id);
            if (sector_id < 0)
                return;
            lotsofcolourglass(source, wall_id, 80);
            wal->cstat = 0;
            if (wal->nextwall >= 0)
                wall[wal->nextwall].cstat = 0;
            play_sprite_sound(VENT_BUST, source);
            play_sprite_sound(GLASS_BREAKING, source);
            return;
        }
    }

    switch (wal->picnum) {
    case COLAMACHINE:
    case VENDMACHINE:
        breakwall(wal->picnum + 2, source, wall_id);
        play_sprite_sound(VENT_BUST, source);
        return;

    /* Only the two vending tiles above still break. Keep a matching
     * group of inert Duke labels for the remaining comparisons. The
     * optimizer discards some tests, so the full list is inferred. */
    case W_TECHWALL1:
    case W_TECHWALL2:
    case W_TECHWALL3:
    case W_TECHWALL4:
    case W_TECHWALL16:
    case OJ:
    case FEMPIC2:
    case FEMPIC3:
    case BORNTOBEWILDSCREEN:
    case W_TECHWALL5:
    case W_TECHWALL6:
    case W_TECHWALL7:
    case W_TECHWALL8:
    case W_TECHWALL9:
    case W_MILKSHELF:
        break;
    }
}

void checkplayerhurt(struct Player *p, short j)
{
    /* The high two bits distinguish sprite and wall collisions. */
    if ((j & 0xc000) == 0xc000) {
        j &= (MAXSPRITES - 1);

        switch (sprite[j].picnum) {
        case CACTUS:
            if (p->hurt_delay < 8) {
                sprite[p->i].extra -= 5;

                p->hurt_delay = 16;
                p->pals_time = 32;
                p->pals[0] = 32;
                p->pals[1] = 0;
                p->pals[2] = 0;
                play_sprite_sound(DUKE_LONGTERM_PAIN, p->i);
            }
            break;
        }
        return;
    }

    if ((j & 0xc000) != 0x8000)
        return;
    j &= (MAXWALLS - 1);

    if (p->hurt_delay > 0)
        p->hurt_delay--;
    else if (wall[j].cstat & 85)
        switch (wall[j].overpicnum) {
        case W_FORCEFIELD:
        case W_FORCEFIELD + 1:
        case W_FORCEFIELD + 2:
            sprite[p->i].extra -= 5;

            p->hurt_delay = 16;
            p->pals_time = 32;
            p->pals[0] = 32;
            p->pals[1] = 0;
            p->pals[2] = 0;

            p->posxv = -((unsigned long)sintable[(p->ang + 512) & 2047] << 8);
            p->posyv = -((unsigned long)sintable[(p->ang) & 2047] << 8);
            play_sprite_sound(DUKE_LONGTERM_PAIN, p->i);

            checkhitwall(p->i, j, (unsigned long)p->posx + (sintable[(p->ang + 512) & 2047] >> 9),
                         (unsigned long)p->posy + (sintable[p->ang & 2047] >> 9), p->posz, -1);

            break;

        case BIGFORCE:
            p->hurt_delay = 26;
            checkhitwall(p->i, j, (unsigned long)p->posx + (sintable[(p->ang + 512) & 2047] >> 9),
                         (unsigned long)p->posy + (sintable[p->ang & 2047] >> 9), p->posz, -1);
            break;
        }
}

char checkhitceiling(short sector_id)
{
    short i, j;

    switch (sector[sector_id].ceilingpicnum) {
    case WALLLIGHT1:
    case WALLLIGHT2:
    case WALLLIGHT3:
    case WALLLIGHT4:
    case TECHLIGHT2:
    case TECHLIGHT4:

        /* Debris follows the local player, sound follows the viewer. */
        ceilingglass(ps[myconnectindex].i, sector_id, 10);
        play_sprite_sound(GLASS_BREAKING, ps[screenpeek].i);

        if (sector[sector_id].ceilingpicnum == WALLLIGHT1)
            sector[sector_id].ceilingpicnum = WALLLIGHTBUST1;

        if (sector[sector_id].ceilingpicnum == WALLLIGHT2)
            sector[sector_id].ceilingpicnum = WALLLIGHTBUST2;

        if (sector[sector_id].ceilingpicnum == WALLLIGHT3)
            sector[sector_id].ceilingpicnum = WALLLIGHTBUST3;

        if (sector[sector_id].ceilingpicnum == WALLLIGHT4)
            sector[sector_id].ceilingpicnum = WALLLIGHTBUST4;

        if (sector[sector_id].ceilingpicnum == TECHLIGHT2)
            sector[sector_id].ceilingpicnum = TECHLIGHTBUST2;

        if (sector[sector_id].ceilingpicnum == TECHLIGHT4)
            sector[sector_id].ceilingpicnum = TECHLIGHTBUST4;

        if (!sector[sector_id].hitag) {
            i = headspritesect[sector_id];
            while (i >= 0) {
                if (sprite[i].picnum == SECTOREFFECTOR && sprite[i].lotag == 12) {
                    j = headspritestat[3];
                    while (j >= 0) {
                        if (sprite[j].hitag == sprite[i].hitag)
                            hittype[j].temp_data[3] = 1;
                        j = nextspritestat[j];
                    }
                    break;
                }
                i = nextspritesect[i];
            }
        }

        i = headspritestat[3];
        j = krand() & 1;
        while (i >= 0) {
            if (sprite[i].hitag == (sector[sector_id].hitag) && sprite[i].lotag == 3) {
                hittype[i].temp_data[2] = j;
                hittype[i].temp_data[4] = 1;
            }
            i = nextspritestat[i];
        }

        return 1;
    }

    return 0;
}

/* Sprite hits. These names follow the inherited tile and sound IDs. */
#define POOLBALLHIT 8
#define SQUISHED 69
#define BPANNEL1 341
#define PANNEL1 342
#define PANNEL2 343
#define FANSHADOW 412
#define FANSHADOWBROKE 416
#define SATELITE 516
#define FUELPOD 517
#define DOMELITE 551
#define CHAIR1 556
#define CHAIR2 557
#define BROKENCHAIR 559
#define WATERFOUNTAIN 563
#define WATERFOUNTAINBROKE 567
#define TOILET 569
#define STALL 571
#define STALLBROKE 573
#define GRATE1 595
#define BGRATE1 596
#define SOLARPANNEL 602
#define ANTENNA 607
#define TOILETBROKE 615
#define PIPE2 616
#define PIPE1B 617
#define PIPE3 618
#define PIPE1 619
#define CAMERA1 621
#define PIPE2B 633
#define VACUUM 669
#define SCALE 678
#define CHAIR3 680
#define CAMERALIGHT 685
#define MOVIECAMERA 686
#define IVUNIT 689
#define POT1 694
#define POT2 695
#define POT3 697
#define PIPE3B 700
#define WAITTOBESEATED 716
#define STATUE 753
#define VASE 765
#define SUSHIPLATE1 768
#define SUSHIPLATE2 769
#define SUSHIPLATE3 774
#define SUSHIPLATE4 779
#define SUSHIPLATE5 792
#define STATUEFLASH 869
#define STRIPEBALL 901
#define QUEBALL 902
#define TREE1 908
#define TREE2 910
#define TOILETWATER 921
#define CACTUSBROKE 939
#define BROKEFIREHYDRENT 950
#define BOX 951
#define BOTTLE1 954
#define BOTTLE2 955
#define BOTTLE3 956
#define BOTTLE4 957
#define HYDROPLANT 969
#define OCEANSPRITE1 971
#define OCEANSPRITE2 972
#define OCEANSPRITE3 973
#define OCEANSPRITE4 974
#define OCEANSPRITE5 975
#define CONE 978
#define HANGLIGHT 979
#define TIRE 990
#define PIPE5 994
#define PIPE6 995
#define PIPE4 996
#define PIPE4B 997
#define BROKEHYDROPLANT 1003
#define PIPE5B 1005
#define BOTTLE5 1012
#define BOTTLE6 1013
#define BOTTLE8 1014
#define BOTTLE7 1025
#define CIRCLEPANNEL 1113
#define CIRCLEPANNELBROKE 1114
#define BOTTLE10 1157
#define BOTTLE11 1158
#define BOTTLE12 1159
#define BOTTLE13 1160
#define BOTTLE14 1161
#define BOTTLE15 1162
#define BOTTLE16 1163
#define BOTTLE17 1164
#define BOTTLE18 1165
#define BOTTLE19 1166
#define PIPE6B 1260
#define MONK 1352
#define SPACEMARINE 1353
#define LUKE 1354
#define INDY 1355
#define FETUS 1358
#define FETUSBROKE 1359
#define PLAYERONWATER 1420
#define SHARK 1550
#define FIRELASER 1625
#define FREEZEBLAST 1641
#define SHRINKSPARK 1646
#define DRONE 1880
#define COMMANDER 1920
#define RECON 1960
#define TANK 1975
#define JIBS1 2245
#define JIBS2 2250
#define JIBS3 2255
#define JIBS4 2260
#define JIBS5 2265
#define BURNING 2270
#define JIBS6 2286
#define BLOODSPLAT1 2296
#define BLOODSPLAT3 2297
#define BLOODSPLAT2 2298
#define BLOODSPLAT4 2299
#define SMALLSMOKE 2329
#define ROTATEGUN 2360
#define GREENSLIME 2370
#define SCRAP1 2400
#define SCRAP3 2408
#define FORCESPHERE 2590
#define SHOTSPARK1 2595
#define BOSS1 2630
#define BOSS2 2710
#define BOSS3 2760
#define PANNEL3 4099
#define BPANNEL3 4100
#define TRIPODCAMERA 4444
#define GENERICPOLE2 4465
#define BOSS4 4740
#define JURYGUY 4943
#define MAXSECTORS 1024
#define SLEEPTIME 1536
#define CLIPMASK0 0x10001
#ifdef GAME_UPDATE
#define SLOT_SHIFT 3
#else
#define SLOT_SHIFT 0
#endif
#define SHOTGUN_WEAPON (7 + SLOT_SHIFT)
extern void lotsofmoney(spritetype *, short);
extern void shoot(short, short);
extern short badguy(spritetype *);
extern unsigned char actor_flags[];
extern long *actorscrptr[], player_skill;
extern char freezerhurtowner;
extern void sound(short);
extern void guts(spritetype *, short, short, short);
extern int pushmove(long *, long *, long *, short *, long, long, long, unsigned long);
extern int changespritesect(short, short), changespritestat(short, short);
extern void setpal(struct Player *);

/* The target number is masked before dispatch. The incoming sprite
 * and the owner and script references used by its branch must be valid. */
void checkhitsprite(short i, short source)
{
    short j, k, p;
    spritetype *s;

    i &= (MAXSPRITES - 1);

    switch (sprite[i].picnum) {
    case OCEANSPRITE1:
    case OCEANSPRITE2:
    case OCEANSPRITE3:
    case OCEANSPRITE4:
    case OCEANSPRITE5:
        spawn(i, SMALLSMOKE);
        deletesprite(i);
        break;
    case QUEBALL:
    case STRIPEBALL:
        if (sprite[source].picnum == QUEBALL || sprite[source].picnum == STRIPEBALL) {
            sprite[source].xvel = (sprite[i].xvel >> 1) + (sprite[i].xvel >> 2);
            sprite[source].ang -= (sprite[i].ang * 2) + 1024;
            sprite[i].ang = getangle(sprite[i].x - (unsigned long)sprite[source].x,
                                     sprite[i].y - (unsigned long)sprite[source].y) -
                            512;
            if (sample_state[POOLBALLHIT].count < 2)
                play_sprite_sound(POOLBALLHIT, i);
        } else {
            if (krand() & 3) {
                sprite[i].xvel = 164;
                sprite[i].ang = sprite[source].ang;
            } else {
                lotsofglass(i, -1, 3);
                deletesprite(i);
            }
        }
        break;
    case TREE1:
    case TREE2:
    case TIRE:
    case CONE:
    case BOX:
        switch (sprite[source].picnum) {
        case RADIUSEXPLOSION:
        case RPG:
        case FIRELASER:
        case HYDRENT:
        case HEAVYHBOMB:
            if (hittype[i].temp_data[0] == 0) {
                sprite[i].cstat &= ~257;
                hittype[i].temp_data[0] = 1;
                spawn(i, BURNING);
            }
            break;
        }
        break;
    case CACTUS:
        switch (sprite[source].picnum) {
        case RADIUSEXPLOSION:
        case RPG:
        case FIRELASER:
        case HYDRENT:
        case HEAVYHBOMB:
            for (k = 0; k < 64; k++) {
                j = EGS(sprite[i].sectnum, sprite[i].x, sprite[i].y,
                        sprite[i].z - (unsigned long)(krand() % (48 << 8)), SCRAP3 + (krand() & 3),
                        -8, 48, 48, krand() & 2047, (krand() & 63) + 64,
                        -(krand() & 4095) - (sprite[i].zvel >> 2), i, 5);
                sprite[j].pal = 8;
            }

            if (sprite[i].picnum == CACTUS)
                sprite[i].picnum = CACTUSBROKE;
            sprite[i].cstat &= ~257;

            break;
        }
        break;

    case HANGLIGHT:
    case GENERICPOLE2:
        for (k = 0; k < 6; k++)
            EGS(sprite[i].sectnum, sprite[i].x, sprite[i].y, sprite[i].z - (8UL << 8),
                SCRAP1 + (krand() & 15), -8, 48, 48, krand() & 2047, (krand() & 63) + 64,
                -(krand() & 4095) - (sprite[i].zvel >> 2), i, 5);
        play_sprite_sound(GLASS_HEAVYBREAK, i);
        deletesprite(i);
        break;

    case FANSPRITE:
        sprite[i].picnum = FANSPRITEBROKE;
        sprite[i].cstat &= (65535 - 257);
        if (sector[sprite[i].sectnum].floorpicnum == FANSHADOW)
            sector[sprite[i].sectnum].floorpicnum = FANSHADOWBROKE;

        play_sprite_sound(GLASS_HEAVYBREAK, i);
        s = &sprite[i];
        for (j = 0; j < 16; j++)
            RANDOM_SCRAP(s, i);

        break;
    case WATERFOUNTAIN:
    case WATERFOUNTAIN + 1:
    case WATERFOUNTAIN + 2:
    case WATERFOUNTAIN + 3:
        sprite[i].picnum = WATERFOUNTAINBROKE;
        spawn(i, TOILETWATER);
        break;
    case SATELITE:
    case FUELPOD:
    case SOLARPANNEL:
    case ANTENNA:
        /* The script supplies the impact strength to ignore. */
        if (sprite[source].extra != *actorscrptr[SHOTSPARK1]) {
            for (j = 0; j < 15; j++)
                EGS(sprite[i].sectnum, sprite[i].x, sprite[i].y,
                    sector[sprite[i].sectnum].floorz - (12UL << 8) - (j << 9),
                    SCRAP1 + (krand() & 15), -8, 64, 64, krand() & 2047, (krand() & 127) + 64,
                    -(krand() & 511) - 256, i, 5);
            spawn(i, EXPLOSION2);
            deletesprite(i);
        }
        break;
    case BOTTLE1:
    case BOTTLE2:
    case BOTTLE3:
    case BOTTLE4:
    case BOTTLE5:
    case BOTTLE6:
    case BOTTLE8:
    case BOTTLE10:
    case BOTTLE11:
    case BOTTLE12:
    case BOTTLE13:
    case BOTTLE14:
    case BOTTLE15:
    case BOTTLE16:
    case BOTTLE17:
    case BOTTLE18:
    case BOTTLE19:
    case WATERFOUNTAINBROKE:
    case DOMELITE:
    case SUSHIPLATE1:
    case SUSHIPLATE2:
    case SUSHIPLATE3:
    case SUSHIPLATE4:
    case SUSHIPLATE5:
    case WAITTOBESEATED:
    case VASE:
    case STATUEFLASH:
    case STATUE:
        if (sprite[i].picnum == BOTTLE10)
            lotsofmoney(&sprite[i], 4 + (krand() & 3));
        else if (sprite[i].picnum == STATUE || sprite[i].picnum == STATUEFLASH) {
            lotsofcolourglass(i, -1, 40);
            play_sprite_sound(GLASS_HEAVYBREAK, i);
        } else if (sprite[i].picnum == VASE)
            lotsofglass(i, -1, 40);

        play_sprite_sound(GLASS_BREAKING, i);
        sprite[i].ang = krand() & 2047;
        lotsofglass(i, -1, 8);
        deletesprite(i);
        break;
    case FETUS:
        sprite[i].picnum = FETUSBROKE;
        play_sprite_sound(GLASS_BREAKING, i);
        lotsofglass(i, -1, 10);
        break;
    case FETUSBROKE:
        for (j = 0; j < 48; j++) {
            shoot(i, BLOODSPLAT1);
            sprite[i].ang += 333;
        }
        play_sprite_sound(GLASS_HEAVYBREAK, i);
        play_sprite_sound(SQUISHED, i);
        /* Fall through for the glass and sprite removal. */
    case BOTTLE7:
        play_sprite_sound(GLASS_BREAKING, i);
        lotsofglass(i, -1, 10);
        deletesprite(i);
        break;
    case HYDROPLANT:
        sprite[i].picnum = BROKEHYDROPLANT;
        play_sprite_sound(GLASS_BREAKING, i);
        lotsofglass(i, -1, 10);
        break;

    case FORCESPHERE:
        sprite[i].xrepeat = 0;
        hittype[sprite[i].owner].temp_data[0] = 32;
        hittype[sprite[i].owner].temp_data[1] = !hittype[sprite[i].owner].temp_data[1];
        hittype[sprite[i].owner].temp_data[2] += 1UL;
        spawn(i, EXPLOSION2);
        break;

    case BROKEHYDROPLANT:
        if (sprite[i].cstat & 1) {
            play_sprite_sound(GLASS_BREAKING, i);
            sprite[i].z += 16UL << 8;
            sprite[i].cstat = 0;
            lotsofglass(i, -1, 5);
        }
        break;

    case TOILET:
        sprite[i].picnum = TOILETBROKE;
        sprite[i].cstat |= (krand() & 1) << 2;
        sprite[i].cstat &= ~257;
        spawn(i, TOILETWATER);
        play_sprite_sound(GLASS_BREAKING, i);
        break;

    case STALL:
        sprite[i].picnum = STALLBROKE;
        sprite[i].cstat |= (krand() & 1) << 2;
        sprite[i].cstat &= ~257;
        spawn(i, TOILETWATER);
        play_sprite_sound(GLASS_HEAVYBREAK, i);
        break;

    case HYDRENT:
        sprite[i].picnum = BROKEFIREHYDRENT;
        spawn(i, TOILETWATER);

#ifdef GAME_UPDATE
        /* Only the update emits the five additional hydrant fragments. */
        for (k = 0; k < 5; k++) {
            j = EGS(sprite[i].sectnum, sprite[i].x, sprite[i].y,
                    sprite[i].z - (unsigned long)(krand() % (48 << 8)), SCRAP3 + (krand() & 3), -8,
                    48, 48, krand() & 2047, (krand() & 63) + 64,
                    -(krand() & 4095) - (sprite[i].zvel >> 2), i, 5);
            sprite[j].pal = 2;
        }
#endif
        play_sprite_sound(GLASS_HEAVYBREAK, i);
        break;

    case GRATE1:
        sprite[i].picnum = BGRATE1;
        sprite[i].cstat &= (65535 - 256 - 1);
        play_sprite_sound(VENT_BUST, i);
        break;

    case CIRCLEPANNEL:
        sprite[i].picnum = CIRCLEPANNELBROKE;
        sprite[i].cstat &= (65535 - 256 - 1);
        play_sprite_sound(VENT_BUST, i);
        break;
    case PANNEL1:
    case PANNEL2:
        sprite[i].picnum = BPANNEL1;
        sprite[i].cstat &= (65535 - 256 - 1);
        play_sprite_sound(VENT_BUST, i);
        break;
    case PANNEL3:
        sprite[i].picnum = BPANNEL3;
        sprite[i].cstat &= (65535 - 256 - 1);
        play_sprite_sound(VENT_BUST, i);
        break;
    case PIPE1:
    case PIPE2:
    case PIPE3:
    case PIPE4:
    case PIPE5:
    case PIPE6:
        switch (sprite[i].picnum) {
        case PIPE1:
            sprite[i].picnum = PIPE1B;
            break;
        case PIPE2:
            sprite[i].picnum = PIPE2B;
            break;
        case PIPE3:
            sprite[i].picnum = PIPE3B;
            break;
        case PIPE4:
            sprite[i].picnum = PIPE4B;
            break;
        case PIPE5:
            sprite[i].picnum = PIPE5B;
            break;
        case PIPE6:
            sprite[i].picnum = PIPE6B;
            break;
        }

        j = spawn(i, STEAM);
        sprite[j].z = sector[sprite[i].sectnum].floorz - (32UL << 8);
        break;

    case MONK:
    case LUKE:
    case INDY:
    case JURYGUY:
        play_sprite_sound(sprite[i].lotag, i);
        spawn(i, sprite[i].hitag);
        /* Fall through to the common health check. */
    case SPACEMARINE:
        sprite[i].extra -= sprite[source].extra;
        if (sprite[i].extra > 0)
            break;
        sprite[i].ang = krand() & 2047;
        shoot(i, BLOODSPLAT1);
        sprite[i].ang = krand() & 2047;
        shoot(i, BLOODSPLAT2);
        sprite[i].ang = krand() & 2047;
        shoot(i, BLOODSPLAT3);
        sprite[i].ang = krand() & 2047;
        shoot(i, BLOODSPLAT4);
        sprite[i].ang = krand() & 2047;
        shoot(i, BLOODSPLAT1);
        sprite[i].ang = krand() & 2047;
        shoot(i, BLOODSPLAT2);
        sprite[i].ang = krand() & 2047;
        shoot(i, BLOODSPLAT3);
        sprite[i].ang = krand() & 2047;
        shoot(i, BLOODSPLAT4);
        guts(&sprite[i], JIBS1, 1, myconnectindex);
        guts(&sprite[i], JIBS2, 2, myconnectindex);
        guts(&sprite[i], JIBS3, 3, myconnectindex);
        guts(&sprite[i], JIBS4, 4, myconnectindex);
        guts(&sprite[i], JIBS5, 1, myconnectindex);
        guts(&sprite[i], JIBS3, 6, myconnectindex);
        sound(SQUISHED);
        deletesprite(i);
        break;
    case CHAIR1:
    case CHAIR2:
        sprite[i].picnum = BROKENCHAIR;
        sprite[i].cstat = 0;
        break;
    case CHAIR3:
    case MOVIECAMERA:
    case SCALE:
    case VACUUM:
    case CAMERALIGHT:
    case IVUNIT:
    case POT1:
    case POT2:
    case POT3:
    case TRIPODCAMERA:
        play_sprite_sound(GLASS_HEAVYBREAK, i);
        s = &sprite[i];
        for (j = 0; j < 16; j++)
            RANDOM_SCRAP(s, i);
        deletesprite(i);
        break;
    /* A water proxy redirects the remaining checks to its owner. */
    case PLAYERONWATER:
        i = sprite[i].owner;
        /* Fall through. */
    default:
        if ((sprite[i].cstat & 16) && sprite[i].hitag == 0 && sprite[i].lotag == 0 &&
            sprite[i].statnum == 0)
            break;

        if ((sprite[source].picnum == FREEZEBLAST || sprite[source].owner != i) &&
            sprite[i].statnum != 4) {
            if (badguy(&sprite[i]) == 1) {
                if (sprite[source].picnum == RPG)
                    sprite[source].extra *= 2;

                if ((sprite[i].picnum != DRONE) && (sprite[i].picnum != ROTATEGUN) &&
                    (sprite[i].picnum != COMMANDER) &&
                    (sprite[i].picnum < GREENSLIME || sprite[i].picnum > GREENSLIME + 7) &&
                    sprite[source].picnum != FREEZEBLAST && actor_flags[sprite[i].picnum] == 0) {
                    j = spawn(source, JIBS6);
                    if (sprite[source].pal == 6)
                        sprite[j].pal = 6;
                    sprite[j].z += (4UL << 8);
                    sprite[j].xvel = 16;
                    sprite[j].xrepeat = sprite[j].yrepeat = 24;
                    sprite[j].ang += 32 - (krand() & 63);
                }

                j = sprite[source].owner;

                if (j >= 0 && sprite[j].picnum == APLAYER && sprite[i].picnum != ROTATEGUN &&
                    sprite[i].picnum != DRONE)
                    if (ps[sprite[j].yvel].curr_weapon == SHOTGUN_WEAPON) {
                        shoot(i, BLOODSPLAT3);
                        shoot(i, BLOODSPLAT1);
                        shoot(i, BLOODSPLAT2);
                        shoot(i, BLOODSPLAT4);
                    }

                if (sprite[i].picnum != TANK && sprite[i].picnum != BOSS1 &&
                    sprite[i].picnum != BOSS4 && sprite[i].picnum != BOSS2 &&
                    sprite[i].picnum != BOSS3 && sprite[i].picnum != RECON &&
                    sprite[i].picnum != ROTATEGUN) {
                    if ((sprite[i].cstat & 48) == 0)
                        sprite[i].ang = (sprite[source].ang + 1024) & 2047;
                    sprite[i].xvel = -(sprite[source].extra * 4);
                    j = sprite[i].sectnum;
                    pushmove(&sprite[i].x, &sprite[i].y, &sprite[i].z, &j, 128L, (4L << 8),
                             (4L << 8), CLIPMASK0);
                    if (j != sprite[i].sectnum && j >= 0 && j < MAXSECTORS)
                        changespritesect(i, j);
                }

                if (sprite[i].statnum == 2) {
                    changespritestat(i, 1);
                    hittype[i].timetosleep = SLEEPTIME;
                }
                if ((sprite[i].xrepeat < 24 || sprite[i].picnum == SHARK) &&
                    sprite[source].picnum == SHRINKSPARK)
                    return;
            }

            if (sprite[i].statnum != 2) {
                if (sprite[source].picnum == FREEZEBLAST &&
                    ((sprite[i].picnum == APLAYER && sprite[i].pal == 1) ||
                     (freezerhurtowner == 0 && sprite[source].owner == i)))
                    return;

                hittype[i].picnum = sprite[source].picnum;
                hittype[i].extra += sprite[source].extra;
                hittype[i].ang = sprite[source].ang;
                hittype[i].owner = sprite[source].owner;
            }

            /* A player hit releases remote camera control before the
             * shrink check. Skill scales the incoming sprite after
             * the hit record has already accumulated its damage. */
            if (sprite[i].statnum == 10) {
                p = sprite[i].yvel;
                if (ps[p].newowner >= 0) {
                    ps[p].newowner = -1;
                    ps[p].posx = ps[p].oposx;
                    ps[p].posy = ps[p].oposy;
                    ps[p].posz = ps[p].oposz;
                    ps[p].ang = ps[p].oang;

                    updatesector(ps[p].posx, ps[p].posy, &ps[p].cursectnum);
                    setpal(&ps[p]);

                    j = headspritestat[1];
                    while (j >= 0) {
                        if (sprite[j].picnum == CAMERA1)
                            sprite[j].yvel = 0;
                        j = nextspritestat[j];
                    }
                }

                if (sprite[i].xrepeat < 24 && sprite[source].picnum == SHRINKSPARK)
                    return;

                if (sprite[hittype[i].owner].picnum != APLAYER && player_skill >= 3)
                    sprite[source].extra += (sprite[source].extra >> 1);
            }
        }
        break;
    }
}

/* Copy both heights from shaded warp effectors to the entire group.
 * Later sources in list order may already have been updated. */
void alignwarpelevators(void)
{
    short i, j;

    i = headspritestat[3];
    while (i >= 0) {
        if (sprite[i].lotag == 17 && sprite[i].shade > 16) {
            j = headspritestat[3];
            while (j >= 0) {
                if (sprite[j].lotag == 17 && i != j && sprite[i].hitag == sprite[j].hitag) {
                    sector[sprite[j].sectnum].floorz = sector[sprite[i].sectnum].floorz;
                    sector[sprite[j].sectnum].ceilingz = sector[sprite[i].sectnum].ceilingz;
                }

                j = nextspritestat[j];
            }
        }
        i = nextspritestat[i];
    }
}

/* Synchronized keys and map interactions. */
#define SHORT_CIRCUIT 21
#define DUKE_URINATE 28
#define DUKE_DRINKING 36
#define FLUSH_TOILET 79
#define NUKEBUTTON 142
#define DUKE_SEARCH2 207
#define DUKE_SEARCH 209
#define MONITOR_ACTIVE 212
#define VIEWSCREEN2 499
#define VIEWSCREEN 502
#define NAKED1 603
#define PLUG 1069
#define PODFEM1 1294
#define FEM1 1312
#define FEM2 1317
#define FEM3 1321
#define FEM5 1323
#define FEM4 1325
#define FEM6 1334
#define FEM8 1336
#define FEM7 1395
#define FEM9 3450
#define FEM10 4864
#define TOUGHGAL 4866
#define MODE_TYPE 16
extern long lockout, coop, max_player_health, neartaghitdist;
extern short secretlevel, neartagsector, neartagwall, neartagsprite;
extern char cashman;
extern volatile unsigned char KB_KeyDown[];
extern long hits(short), hitasprite(short, short *), hitawall(struct Player *, short *);
extern int neartag(long, long, long, short, short, short *, short *, short *, long *, long, char);

#define DUKE_JETPACK_ON 49
#define DUKE_JETPACK_IDLE 50
#define DUKE_JETPACK_OFF 51
#define TELEPORTER 70
#define NITEVISION_ONOFF 213
#define DUKE_USEMEDKIT 216
#define DUKE_TAKEPILLS 217
#define DUKE_SCREAM 245
#define KNEE_WEAPON 0
#define PISTOL_WEAPON (6 + SLOT_SHIFT)
#define CHAINGUN_WEAPON (8 + SLOT_SHIFT)
#define RPG_WEAPON (9 + SLOT_SHIFT)
#define HANDBOMB_WEAPON (10 + SLOT_SHIFT)
#define SHRINKER_WEAPON (11 + SLOT_SHIFT)
#define DEVISTATOR_WEAPON (12 + SLOT_SHIFT)
#define TRIPBOMB_WEAPON (13 + SLOT_SHIFT)
#define FREEZE_WEAPON (14 + SLOT_SHIFT)
#define HANDREMOTE_WEAPON (15 + SLOT_SHIFT)
#define GROW_WEAPON (16 + SLOT_SHIFT)
#define NUMPAGES 1
extern short pause_on;
extern unsigned char text_changed, status_changed;
extern int music_enabled;
extern void MUSIC_Continue(void), MUSIC_Pause(void), FX_StopAllSounds(void), clearsoundlocks(void);
extern int FX_StopSound(int);
extern void release_sound(int), addweapon(struct Player *, short), checkavailinven(struct Player *);

void cheatkeys(short player_id)
{
    short i, k;
    char icon;
    unsigned long buttons, selection;
    struct Player *p;

    buttons = sync[player_id].bits;
    p = &ps[player_id];

    if (p->cheat_phase == 1)
        return;

    i = p->aim_mode;
    p->aim_mode = (buttons >> 23) & 1;
    if (p->aim_mode < i)
        p->return_to_center = 9;

    if ((buttons & (1 << 22)) && p->quick_kick == 0)
        if (p->curr_weapon != KNEE_WEAPON || p->kickback_pic == 0) {
            p->quick_kick = 14;
            FTA(80, p);
        }

    if (!(buttons & ((15 << 8) | (1 << 12) | (1 << 15) | (1 << 16) | (1 << 22) | (1 << 19) |
                     (1 << 20) | (1 << 21) | (1 << 24) | (1 << 25) | (1 << 27) | (1 << 28) |
                     (1 << 29) | (1 << 30) | (1UL << 31))))
        p->interface_toggle_flag = 0;
    else if (p->interface_toggle_flag == 0 && (buttons & (1 << 17)) == 0) {
        p->interface_toggle_flag = 1;

        if (buttons & (1 << 21)) {
            KB_KeyDown[0x59] = 0;
            pause_on = !pause_on;
            if (pause_on == 1 && buttons & (1 << 5))
                pause_on = 2;
            if (pause_on) {
                MUSIC_Pause();
                FX_StopAllSounds();
                clearsoundlocks();
            } else {
                if (music_enabled)
                    MUSIC_Continue();
                text_changed = NUMPAGES;
                status_changed = NUMPAGES;
            }
        }

        if (pause_on)
            return;

        if (sprite[p->i].extra <= 0)
            return;

        if (buttons & (1 << 30) && p->newowner == -1) {
            switch (p->inven_icon) {
            case 4:
                buttons |= (1 << 25);
                break;
            case 3:
                buttons |= (1 << 24);
                break;
            case 5:
                buttons |= (1 << 15);
                break;
            case 1:
                buttons |= (1 << 16);
                break;
            case 2:
                buttons |= (1 << 12);
                break;
            }
        }

        if (buttons & (1 << 15) && p->heat_amount > 0) {
            p->heat_on = !p->heat_on;
            setpal(p);
            p->inven_icon = 5;
            play_sprite_sound(NITEVISION_ONOFF, p->i);
            FTA(106 + (!p->heat_on), p);
        }

        if ((buttons & (1 << 12))) {
            if (p->steroids_amount == 400) {
                p->steroids_amount--;
                play_sprite_sound(DUKE_TAKEPILLS, p->i);
                p->inven_icon = 2;
                FTA(12, p);
            }

            return;
        }

        if (p->newowner == -1)
            if (buttons & (1 << 20) || buttons & (1 << 27) || p->refresh_inventory) {
                p->invdisptime = 26 * 2;

                if (buttons & (1 << 27))
                    k = 1;
                else
                    k = 0;

                if (p->refresh_inventory)
                    p->refresh_inventory = 0;
                icon = p->inven_icon;

                i = 0;
            next_icon:
                if (i < 9) {
                    i++;

                    switch (icon) {
                    case 4:
                        if (p->jetpack_amount > 0 && i > 1)
                            break;
                        if (k)
                            icon = 5;
                        else
                            icon = 3;
                        goto next_icon;
                    case 6:
                        if (p->scuba_amount > 0 && i > 1)
                            break;
                        if (k)
                            icon = 7;
                        else
                            icon = 5;
                        goto next_icon;
                    case 2:
                        if (p->steroids_amount > 0 && i > 1)
                            break;
                        if (k)
                            icon = 3;
                        else
                            icon = 1;
                        goto next_icon;
                    case 3:
                        if (p->holoduke_amount > 0 && i > 1)
                            break;
                        if (k)
                            icon = 4;
                        else
                            icon = 2;
                        goto next_icon;
                    case 0:
                    case 1:
                        if (p->firstaid_amount > 0 && i > 1)
                            break;
                        if (k)
                            icon = 2;
                        else
                            icon = 7;
                        goto next_icon;
                    case 5:
                        if (p->heat_amount > 0 && i > 1)
                            break;
                        if (k)
                            icon = 6;
                        else
                            icon = 4;
                        goto next_icon;
                    case 7:
                        if (p->boot_amount > 0 && i > 1)
                            break;
                        if (k)
                            icon = 1;
                        else
                            icon = 6;
                        goto next_icon;
                    }
                } else
                    icon = 0;

                p->inven_icon = icon;

                switch (icon) {
                case 1:
                    FTA(3, p);
                    break;
                case 2:
                    FTA(90, p);
                    break;
                case 3:
                    FTA(91, p);
                    break;
                case 4:
                    FTA(88, p);
                    break;
                case 5:
                    FTA(101, p);
                    break;
                case 6:
                    FTA(89, p);
                    break;
                case 7:
                    FTA(6, p);
                    break;
                }
            }

        /* Zero wraps to ULONG_MAX. Adding one before indexing
         * selection_flags reads falling_counter in that case. */
        selection = ((buttons & (15 << 8)) >> 8) - 1;

        if (selection > 0 && p->kickback_pic > 0)
            p->wantweaponfire = selection;

        if (p->last_pissed_time <= (26 * 218) && p->show_empty_weapon == 0 &&
            p->kickback_pic == 0 && p->quick_kick == 0 && sprite[p->i].xrepeat > 32 &&
            p->access_incs == 0 && p->knee_incs == 0) {
            if ((p->weapon_pos == 0 || (p->holster_weapon && p->weapon_pos == -9))) {
                /* Next and previous still cycle ten original slots. */
                if (selection == 10 || selection == 11) {
                    k = p->curr_weapon;
                    selection = (selection == 10 ? -1 : 1);
                    i = 0;

                    while ((k >= 0 && k < 10) ||
                           (k == GROW_WEAPON && (p->subweapon & (1 << GROW_WEAPON)))) {
                        if (k == GROW_WEAPON) {
                            if (selection == -1)
                                k = 5;
                            else
                                k = 7;
                        } else {
                            k += selection;
                            if (k == 6 && p->subweapon & (1 << GROW_WEAPON))
                                k = GROW_WEAPON;
                        }

                        if (k == -1)
                            k = 9;
                        else if (k == 10)
                            k = 0;

                        if (p->gotweapon[k] && p->ammo_amount[k] > 0) {
                            if (k == SHRINKER_WEAPON && p->subweapon & (1 << GROW_WEAPON))
                                k = GROW_WEAPON;
                            selection = k;
                            break;
                        } else if (k == GROW_WEAPON && p->ammo_amount[GROW_WEAPON] == 0 &&
                                   p->gotweapon[SHRINKER_WEAPON] &&
                                   p->ammo_amount[SHRINKER_WEAPON] > 0) {
                            selection = SHRINKER_WEAPON;
                            p->subweapon &= ~(1 << GROW_WEAPON);
                            break;
                        } else if (k == SHRINKER_WEAPON && p->ammo_amount[SHRINKER_WEAPON] == 0 &&
                                   p->gotweapon[SHRINKER_WEAPON] &&
                                   p->ammo_amount[GROW_WEAPON] > 0) {
                            selection = GROW_WEAPON;
                            p->subweapon |= (1 << GROW_WEAPON);
                            break;
                        }

                        i++;
                        if (i == 10) {
                            addweapon(p, KNEE_WEAPON);
                            break;
                        }
                    }
                }

                k = -1;

                if (selection == HANDBOMB_WEAPON && p->ammo_amount[HANDBOMB_WEAPON] == 0) {
                    k = headspritestat[1];
                    while (k >= 0) {
                        if (sprite[k].picnum == HEAVYHBOMB && sprite[k].owner == p->i) {
                            p->gotweapon[HANDBOMB_WEAPON] = 1;
                            selection = HANDREMOTE_WEAPON;
                            break;
                        }
                        k = nextspritestat[k];
                    }
                }

                if (selection == SHRINKER_WEAPON) {
                    if (screenpeek == player_id)
                        status_changed = NUMPAGES;

                    if (p->curr_weapon != GROW_WEAPON && p->curr_weapon != SHRINKER_WEAPON) {
                        if (p->ammo_amount[GROW_WEAPON] > 0) {
                            if ((p->subweapon & (1 << GROW_WEAPON)) == (1 << GROW_WEAPON))
                                selection = GROW_WEAPON;
                            else if (p->ammo_amount[SHRINKER_WEAPON] == 0) {
                                selection = GROW_WEAPON;
                                p->subweapon |= (1 << GROW_WEAPON);
                            }
                        } else if (p->ammo_amount[SHRINKER_WEAPON] > 0)
                            p->subweapon &= ~(1 << GROW_WEAPON);
                    } else if (p->curr_weapon == SHRINKER_WEAPON) {
                        p->subweapon |= (1 << GROW_WEAPON);
                        selection = GROW_WEAPON;
                    } else
                        p->subweapon &= ~(1 << GROW_WEAPON);
                }

                if (p->holster_weapon) {
                    buttons |= 1 << 19;
                    p->weapon_pos = -9;
                } else if (p->selection_flags[1UL + selection] && p->curr_weapon != selection)
                    switch (selection) {
                    case KNEE_WEAPON:
                        addweapon(p, KNEE_WEAPON);
                        break;
                    case PISTOL_WEAPON:
                        if (p->ammo_amount[PISTOL_WEAPON] == 0)
                            if (p->show_empty_weapon == 0) {
                                p->last_full_weapon = p->curr_weapon;
                                p->show_empty_weapon = 32;
                            }
                        addweapon(p, PISTOL_WEAPON);
                        break;
                    case SHOTGUN_WEAPON:
                        if (p->ammo_amount[SHOTGUN_WEAPON] == 0 && p->show_empty_weapon == 0) {
                            p->last_full_weapon = p->curr_weapon;
                            p->show_empty_weapon = 32;
                        }
                        addweapon(p, SHOTGUN_WEAPON);
                        break;
                    case CHAINGUN_WEAPON:
                        if (p->ammo_amount[CHAINGUN_WEAPON] == 0 && p->show_empty_weapon == 0) {
                            p->last_full_weapon = p->curr_weapon;
                            p->show_empty_weapon = 32;
                        }
                        addweapon(p, CHAINGUN_WEAPON);
                        break;
                    case RPG_WEAPON:
                        if (p->ammo_amount[RPG_WEAPON] == 0)
                            if (p->show_empty_weapon == 0) {
                                p->last_full_weapon = p->curr_weapon;
                                p->show_empty_weapon = 32;
                            }
                        addweapon(p, RPG_WEAPON);
                        break;
                    case DEVISTATOR_WEAPON:
                        if (p->ammo_amount[DEVISTATOR_WEAPON] == 0 && p->show_empty_weapon == 0) {
                            p->last_full_weapon = p->curr_weapon;
                            p->show_empty_weapon = 32;
                        }
                        addweapon(p, DEVISTATOR_WEAPON);
                        break;
                    case FREEZE_WEAPON:
                        if (p->ammo_amount[FREEZE_WEAPON] == 0 && p->show_empty_weapon == 0) {
                            p->last_full_weapon = p->curr_weapon;
                            p->show_empty_weapon = 32;
                        }
                        addweapon(p, FREEZE_WEAPON);
                        break;
                    case GROW_WEAPON:
                    case SHRINKER_WEAPON:
                        if (p->ammo_amount[selection] == 0 && p->show_empty_weapon == 0) {
                            p->show_empty_weapon = 32;
                            p->last_full_weapon = p->curr_weapon;
                        }

                        addweapon(p, selection);
                        break;
                    case HANDREMOTE_WEAPON:
                        if (k >= 0) {
                            p->curr_weapon = HANDREMOTE_WEAPON;
                            p->last_weapon = -1;
                            p->weapon_pos = 10;
                        }
                        break;
                    case HANDBOMB_WEAPON:
                        if (p->ammo_amount[HANDBOMB_WEAPON] > 0 && p->gotweapon[HANDBOMB_WEAPON])
                            addweapon(p, HANDBOMB_WEAPON);
                        break;
                    case TRIPBOMB_WEAPON:
                        if (p->ammo_amount[TRIPBOMB_WEAPON] > 0 && p->gotweapon[TRIPBOMB_WEAPON])
                            addweapon(p, TRIPBOMB_WEAPON);
                        break;
                    }
            }

            if (buttons & (1 << 19)) {
                if (p->curr_weapon > KNEE_WEAPON) {
                    if (p->holster_weapon == 0 && p->weapon_pos == 0) {
                        p->holster_weapon = 1;
                        p->weapon_pos = -1;
                        FTA(73, p);
                    } else if (p->holster_weapon == 1 && p->weapon_pos == -9) {
                        p->holster_weapon = 0;
                        p->weapon_pos = 10;
                        FTA(74, p);
                    }
                }
            }
        }

        if (buttons & (1 << 24) && p->newowner == -1) {
            if (p->holoduke_on == -1) {
                if (p->holoduke_amount > 0) {
                    p->inven_icon = 3;

                    p->holoduke_on = i = EGS(p->cursectnum, p->posx, p->posy, p->posz + (30UL << 8),
                                             APLAYER, -64, 0, 0, p->ang, 0, 0, -1, 10);
                    hittype[i].temp_data[3] = hittype[i].temp_data[4] = 0;
                    sprite[i].yvel = player_id;
                    sprite[i].extra = 0;
                    FTA(47, p);
                } else
                    FTA(49, p);
                play_sprite_sound(TELEPORTER, p->holoduke_on);
            } else {
                play_sprite_sound(TELEPORTER, p->holoduke_on);
                p->holoduke_on = -1;
                FTA(48, p);
            }
        }

        if (buttons & (1 << 16)) {
            if (p->firstaid_amount > 0 && sprite[p->i].extra < max_player_health) {
                /* Reuse the unsigned selection for the missing health. */
                selection = max_player_health - sprite[p->i].extra;

                if (p->firstaid_amount > selection) {
                    p->firstaid_amount -= selection;
                    sprite[p->i].extra = max_player_health;
                    p->inven_icon = 1;
                } else {
                    sprite[p->i].extra += p->firstaid_amount;
                    p->firstaid_amount = 0;
                    checkavailinven(p);
                }
                play_sprite_sound(DUKE_USEMEDKIT, p->i);
            }
        }

        if (buttons & (1 << 25) && p->newowner == -1) {
            if (p->jetpack_amount > 0) {
                p->jetpack_on = !p->jetpack_on;
                if (p->jetpack_on) {
                    p->inven_icon = 4;
                    if (p->scream_voice > 0) {
                        FX_StopSound(p->scream_voice);
                        release_sound(DUKE_SCREAM);
                        p->scream_voice = 0;
                    }

                    play_sprite_sound(DUKE_JETPACK_ON, p->i);

                    FTA(52, p);
                } else {
                    p->hard_landing = 0;
                    p->poszv = 0;
                    play_sprite_sound(DUKE_JETPACK_OFF, p->i);
                    stop_last_voice(DUKE_JETPACK_IDLE);
                    stop_last_voice(DUKE_JETPACK_ON);
                    FTA(53, p);
                }
            } else
                FTA(50, p);
        }

        if (buttons & (1 << 28) && p->one_eighty_count == 0)
            p->one_eighty_count = -1024;
    }
}

/* Check sector entry tags before processing use-key edges. */
void checksectors(short player_id)
{
    long i = -1, hitdist;
    struct Player *p;
    short j, hitwall;

    p = &ps[player_id];

    switch (sector[p->cursectnum].lotag) {
    case 32767:
        sector[p->cursectnum].lotag = 0;
        FTA(9, p);
        p->secret_rooms++;
        return;
    case -1:
        for (i = connecthead; i >= 0; i = connectpoint2[i])
            ps[i].gm = MODE_EOL;
        sector[p->cursectnum].lotag = 0;
        if (from_bonus) {
            level_number = from_bonus;
            m_level_number = level_number;
            from_bonus = 0;
        } else {
            level_number += 1UL;
            if ((volume_number && level_number > 10) || level_number > 5)
                level_number = 0;
            m_level_number = level_number;
        }
        return;
    case -2:
        sector[p->cursectnum].lotag = 0;
        p->timebeforeexit = 26 * 8;
        p->customexitsound = sector[p->cursectnum].hitag;
        return;
    default:
        if (sector[p->cursectnum].lotag >= 10000 && sector[p->cursectnum].lotag < 16383) {
            if (player_id == screenpeek || coop == 1)
                play_sprite_sound(sector[p->cursectnum].lotag - 10000, p->i);
            sector[p->cursectnum].lotag = 0;
        }
        break;
    }

    if (p->gm & MODE_TYPE || sprite[p->i].extra <= 0)
        return;

    if (cashman && sync[player_id].bits & (1 << 29))
        lotsofmoney(&sprite[p->i], 2);

    if (p->newowner >= 0) {
        if (klabs(sync[player_id].svel) > 768 || klabs(sync[player_id].fvel) > 768) {
            i = -1;
            goto clear_cameras;
        }
    }

    if (!(sync[player_id].bits & (1 << 29)) && !(sync[player_id].bits & (1UL << 31)))
        p->toggle_key_flag = 0;
    else if (!p->toggle_key_flag) {
        if ((sync[player_id].bits & (1UL << 31))) {
            if (p->newowner >= 0) {
                i = -1;
                goto clear_cameras;
            }
            return;
        }

        neartagsprite = -1;
        p->toggle_key_flag = 1;
        hitwall = -1;

        i = hitawall(p, &hitwall);

        if (i < 1280 && hitwall >= 0 && wall[hitwall].overpicnum == MIRROR)
            if (wall[hitwall].lotag > 0 && sample_state[wall[hitwall].lotag].count == 0 &&
                player_id == screenpeek) {
                play_sprite_sound(wall[hitwall].lotag, p->i);
                return;
            }

        if (hitwall >= 0 && (wall[hitwall].cstat & 16) && wall[hitwall].lotag)
            return;

        /* A remote camera gets one query from the saved position.
         * At the player's position retry higher, then include high tags. */
        if (p->newowner >= 0)
            neartag(p->oposx, p->oposy, p->oposz, sprite[p->i].sectnum, p->oang, &neartagsector,
                    &neartagwall, &neartagsprite, &neartaghitdist, 1280L, 1);
        else {
            neartag(p->posx, p->posy, p->posz, sprite[p->i].sectnum, p->oang, &neartagsector,
                    &neartagwall, &neartagsprite, &neartaghitdist, 1280L, 1);
            if (neartagsprite == -1 && neartagwall == -1 && neartagsector == -1)
                neartag(p->posx, p->posy, p->posz + (8UL << 8), sprite[p->i].sectnum, p->oang,
                        &neartagsector, &neartagwall, &neartagsprite, &neartaghitdist, 1280L, 1);
            if (neartagsprite == -1 && neartagwall == -1 && neartagsector == -1)
                neartag(p->posx, p->posy, p->posz + (16UL << 8), sprite[p->i].sectnum, p->oang,
                        &neartagsector, &neartagwall, &neartagsprite, &neartaghitdist, 1280L, 1);
            if (neartagsprite == -1 && neartagwall == -1 && neartagsector == -1) {
                neartag(p->posx, p->posy, p->posz + (16UL << 8), sprite[p->i].sectnum, p->oang,
                        &neartagsector, &neartagwall, &neartagsprite, &neartaghitdist, 1280L, 3);
                if (neartagsprite >= 0) {
                    switch (sprite[neartagsprite].picnum) {
                    case FEM1:
                    case FEM2:
                    case FEM3:
                    case FEM4:
                    case FEM5:
                    case FEM6:
                    case FEM7:
                    case FEM8:
                    case FEM9:
                    case FEM10:
                    case PODFEM1:
                    case NAKED1:
                    case STATUE:
                    case TOUGHGAL:
                        return;
                    }
                }

                neartagsprite = -1;
                neartagwall = -1;
                neartagsector = -1;
            }
        }

        if (p->newowner == -1 && neartagsprite == -1 && neartagsector == -1 && neartagwall == -1)
            if (isanunderoperator(sector[sprite[p->i].sectnum].lotag))
                neartagsector = sprite[p->i].sectnum;

        if (neartagsector >= 0 && (sector[neartagsector].lotag & 16384))
            return;

        if (neartagsprite == -1 && neartagwall == -1)
            if (sector[p->cursectnum].lotag == 2) {
                hitdist = hitasprite(p->i, &neartagsprite);
                if (hitdist > 1280)
                    neartagsprite = -1;
            }

        if (neartagsprite >= 0) {
            if (checkhitswitch(player_id, neartagsprite, 1))
                return;

            switch (sprite[neartagsprite].picnum) {
            case TOILET:
            case STALL:
                if (p->last_pissed_time == 0) {
                    if (lockout == 0)
                        play_sprite_sound(DUKE_URINATE, p->i);

                    p->last_pissed_time = 26 * 220;
                    p->transporter_hold = 29 * 2;
                    if (p->holster_weapon == 0) {
                        p->holster_weapon = 1;
                        p->weapon_pos = -1;
                    }
                    if (sprite[p->i].extra <= (max_player_health - (max_player_health / 10))) {
                        sprite[p->i].extra += max_player_health / 10;
                        p->last_extra = sprite[p->i].extra;
                    } else if (sprite[p->i].extra < max_player_health)
                        sprite[p->i].extra = max_player_health;
                } else if (sample_state[FLUSH_TOILET].count == 0)
                    play_sprite_sound(FLUSH_TOILET, p->i);
                return;

            case NUKEBUTTON:
                hitawall(p, &j);
                if (j >= 0 && wall[j].overpicnum == 0)
                    if (hittype[neartagsprite].temp_data[0] == 0) {
                        hittype[neartagsprite].temp_data[0] = 1;
                        sprite[neartagsprite].owner = p->i;
                        p->buttonpalette = sprite[neartagsprite].pal;
                        if (p->buttonpalette)
                            secretlevel = sprite[neartagsprite].lotag;
                        else
                            secretlevel = 0;
                    }
                return;
            case WATERFOUNTAIN:
                if (hittype[neartagsprite].temp_data[0] != 1) {
                    hittype[neartagsprite].temp_data[0] = 1;
                    sprite[neartagsprite].owner = p->i;

                    if (sprite[p->i].extra < max_player_health) {
                        sprite[p->i].extra++;
                        play_sprite_sound(DUKE_DRINKING, p->i);
                    }
                }
                return;
            case PLUG:
                play_sprite_sound(SHORT_CIRCUIT, p->i);
                sprite[p->i].extra -= 2 + (krand() & 3);
                p->pals[0] = 48;
                p->pals[1] = 48;
                p->pals[2] = 64;
                p->pals_time = 32;
                break;
            case VIEWSCREEN:
            case VIEWSCREEN2: {
                i = headspritestat[1];

                while (i >= 0) {
                    if (sprite[i].picnum == CAMERA1 && sprite[i].yvel == 0 &&
                        sprite[neartagsprite].hitag == sprite[i].lotag) {
                        sprite[i].yvel = 1;
                        play_sprite_sound(MONITOR_ACTIVE, neartagsprite);

                        sprite[neartagsprite].owner = i;
                        sprite[neartagsprite].yvel = 1;

                        j = p->cursectnum;
                        p->cursectnum = sprite[i].sectnum;
                        setpal(p);
                        p->cursectnum = j;

                        p->newowner = i;
                        return;
                    }
                    i = nextspritestat[i];
                }
            }

                /* Leaving a camera also clears other cameras in use. */
            clear_cameras:
                if (i < 0) {
                    p->posx = p->oposx;
                    p->posy = p->oposy;
                    p->posz = p->oposz;
                    p->ang = p->oang;
                    p->newowner = -1;

                    updatesector(p->posx, p->posy, &p->cursectnum);
                    setpal(p);

                    i = headspritestat[1];
                    while (i >= 0) {
                        if (sprite[i].picnum == CAMERA1)
                            sprite[i].yvel = 0;
                        i = nextspritestat[i];
                    }
                } else if (p->newowner >= 0)
                    p->newowner = -1;

                if (KB_KeyDown[1])
                    KB_KeyDown[1] = 0;

                return;
            }
        }

        if ((sync[player_id].bits & (1 << 29)) == 0)
            return;
        else if (p->newowner >= 0) {
            i = -1;
            goto clear_cameras;
        }

        if (neartagwall == -1 && neartagsector == -1 && neartagsprite == -1)
            if (klabs(hits(p->i)) < 512) {
                if ((krand() & 255) < 16)
                    play_sprite_sound(DUKE_SEARCH2, p->i);
                else
                    play_sprite_sound(DUKE_SEARCH, p->i);
                return;
            }

        if (neartagwall >= 0) {
            if (wall[neartagwall].lotag > 0 && isadoorwall(wall[neartagwall].picnum)) {
                if (hitwall == neartagwall || hitwall == -1)
                    checkhitswitch(player_id, neartagwall, 0);
                return;
            } else if (p->newowner >= 0) {
                i = -1;
                goto clear_cameras;
            }
        }

        if (neartagsector >= 0 && (sector[neartagsector].lotag & 16384) == 0 &&
            isanearoperator(sector[neartagsector].lotag)) {
            i = headspritesect[neartagsector];
            while (i >= 0) {
                if (sprite[i].picnum == ACTIVATOR || sprite[i].picnum == MASTERSWITCH)
                    return;
                i = nextspritesect[i];
            }
            operatesectors(neartagsector, p->i);
        } else if ((sector[sprite[p->i].sectnum].lotag & 16384) == 0) {
            if (isanunderoperator(sector[sprite[p->i].sectnum].lotag)) {
                i = headspritesect[sprite[p->i].sectnum];
                while (i >= 0) {
                    if (sprite[i].picnum == ACTIVATOR || sprite[i].picnum == MASTERSWITCH)
                        return;
                    i = nextspritesect[i];
                }
                operatesectors(sprite[p->i].sectnum, p->i);
            } else
                checkhitswitch(player_id, neartagwall, 0);
        }
    }
}

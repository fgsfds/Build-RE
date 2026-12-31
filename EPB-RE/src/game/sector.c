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

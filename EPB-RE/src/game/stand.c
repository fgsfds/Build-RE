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

/* EPB adaptation of movestandables and bounce in ACTORS.C.
 * Watcom evaluates EGS arguments on the stack right to left, then prepares
 * the registers. Keep the krand calls in these expressions in source order.
 * Coordinate and force arithmetic wraps to 32 bits on the original target. */
#include "actors.h"
#include "actmath.h"

/* Map tiles */
#define TOUCHPLATE 3
#define MASTERSWITCH 8
#define DOORSHOCK 160
#define VIEWSCREEN2 499
#define VIEWSCREEN 502
#define CRACK1 546
#define CRACK4 549
#define WATERFOUNTAIN 563
#define BOLT1 634
#define WATERDRIP 660
#define WATERBUBBLEMAKER 662
#define HURTRAIL 859
#define TREE1 908
#define TREE2 910
#define FIREEXT 916
#define TOILETWATER 921
#define BOX 951
#define CONE 978
#define TIRE 990
#define CRANE 1222
#define BLOODPOOL 1226
#define SEENINEDEAD 1248
#define STEAM 1250
#define CEILINGSTEAM 1255
#define TRASH 1272
#define FLOORFLAME 2333
#define SCRAP6 2390
#define SCRAP3 2408
#define LASERLINE 2567
#define SIDEBOLT1 4525

/* Sound slots */
#define PIPEBOMB_EXPLODE 14
#define LASERTRIP_ARMING 16
#define LASERTRIP_EXPLODE 17
#define GLASS_HEAVYBREAK 20
#define SHORT_CIRCUIT 21
#define DUKE_GRUNT 38
#define SOMETHING_DRIPPING 92

#define CLIPMASK0 0x10001

extern short headspritesect[], nextspritesect[];
extern long tripbombblastradius, pipebombblastradius, seenineblastradius;
extern char earthquaketime;
extern short camsprite;

extern short checkcursectnums(short);
extern short check_activator_motion(short);
extern long hitasprite(short, short *);
extern void hitradius(short, long, long, long, long, long);
extern void getglobalz(short);
extern void operatesectors(short, short);
extern void operateactivators(short, short);
extern void operatemasterswitches(short);
extern void loadtile(short);
extern int ksqrt(long);

#define RANDOM_SCRAP(s, i) \
    EGS((s)->sectnum, (s)->x + (unsigned long)(krand() & 255) - 128, \
        (s)->y + (unsigned long)(krand() & 255) - 128, (s)->z - (8ul << 8) - (krand() & 8191), \
        SCRAP6 + (krand() & 15), -8, 48, 48, krand() & 2047, (krand() & 63) + 64, \
        -512 - (krand() & 2047), (i), 5)

/* Two status-6 paths read the native stack image left by an earlier
 * sprite or the caller. This relies on Watcom's flat DOS addresses,
 * little-endian layout and unsigned bytes and words without padding.
 * Take each slot's address and read its representation directly. Neither
 * path evaluates a signed C local before its first assignment. */
#define FRAME_BYTE(slot) (*(const unsigned char *)(unsigned long)&(slot))
#define FRAME_WORD(slot) (*(const unsigned short *)(unsigned long)&(slot))

void movestandables(void)
{
    short i, j, nexti, m, k, nextj, p, sect;
    long phase, x, *t;
    spritetype *s;

    i = headspritestat[6];
    while (i >= 0) {
        nexti = nextspritestat[i];

        t = &hittype[i].temp_data[0];
        s = &sprite[i];
        sect = s->sectnum;

        if (sect < 0) {
            deletesprite(i);
            goto next_sprite;
        }

        hittype[i].bposx = s->x;
        hittype[i].bposy = s->y;
        hittype[i].bposz = s->z;

        /* Crane state is held in t[0]. The offset index t[4] must
         * have room for three entries in each of msx and msy. */
        if (sprite[i].picnum >= CRANE && sprite[i].picnum <= CRANE + 3) {
            if (s->xvel)
                getglobalz(i);

            if (t[0] == 0) {
                j = headspritesect[t[1]];
                while (j >= 0) {
                    nextj = nextspritesect[j];
                    switch (sprite[j].statnum) {
                    case 1:
                    case 2:
                    case 6:
                    case 10:
                        s->ang = getangle(msx[t[4] + 1] - (unsigned long)s->x,
                                          msy[t[4] + 1] - (unsigned long)s->y);
                        setsprite(j, msx[t[4] + 1], msy[t[4] + 1], sprite[j].z);
                        t[0] += 1ul;
                        goto next_sprite;
                    }
                    j = nextj;
                }
            } else if (t[0] == 1) {
                if (s->xvel < 184) {
                    s->picnum = CRANE + 1;
                    s->xvel += 8;
                }
                ssp(i, CLIPMASK0);
                if (sect == t[1])
                    t[0] += 1ul;
            } else if (t[0] == 2 || t[0] == 7) {
                s->z += 1536ul;

                if (t[0] == 2) {
                    if ((long)(sector[sect].floorz - (unsigned long)s->z) < (64 << 8) &&
                        s->picnum > CRANE)
                        s->picnum--;

                    if ((long)(sector[sect].floorz - (unsigned long)s->z) < (4096 + 1024))
                        t[0] += 1ul;
                }
                if (t[0] == 7) {
                    if ((long)(sector[sect].floorz - (unsigned long)s->z) < (64 << 8)) {
                        if (s->picnum > CRANE)
                            s->picnum--;
                        else {
                            if (s->owner == -2) {
                                /* Before findplayer, the word at ESP+20 must
                                 * already identify a valid player. */
                                play_sprite_sound(DUKE_GRUNT, ps[(short)FRAME_WORD(p)].i);
                                p = findplayer(s, &x);
                                if (ps[p].on_crane == i)
                                    ps[p].on_crane = -1;
                            }
                            t[0] += 1ul;
                            s->owner = -1;
                        }
                    }
                }
            } else if (t[0] == 3) {
                s->picnum++;
                if (s->picnum == (CRANE + 2)) {
                    p = checkcursectnums(t[1]);
                    if (p >= 0 && ps[p].on_ground) {
                        s->owner = -2;
                        ps[p].on_crane = i;
                        play_sprite_sound(DUKE_GRUNT, ps[p].i);
                        ps[p].ang = s->ang + 1024;
                    } else {
                        j = headspritesect[t[1]];
                        while (j >= 0) {
                            switch (sprite[j].statnum) {
                            case 1:
                            case 6:
                                s->owner = j;
                                break;
                            }
                            j = nextspritesect[j];
                        }
                    }

                    t[0] += 1ul;
                    t[2] = 0;
                    goto next_sprite;
                }
            } else if (t[0] == 4) {
                t[2] += 1ul;
                if (t[2] > 10)
                    t[0] += 1ul;
            } else if (t[0] == 5 || t[0] == 8) {
                if (t[0] == 8 && s->picnum < (CRANE + 2))
                    if ((long)(sector[sect].floorz - (unsigned long)s->z) > 8192)
                        s->picnum++;

                if (s->z < msx[t[4] + 2]) {
                    t[0] += 1ul;
                    s->xvel = 0;
                } else
                    s->z -= 1536ul;
            } else if (t[0] == 6) {
                if (s->xvel < 192)
                    s->xvel += 8;
                s->ang = getangle(msx[t[4]] - (unsigned long)s->x, msy[t[4]] - (unsigned long)s->y);
                ssp(i, CLIPMASK0);
                if ((long)((s->x - (unsigned long)msx[t[4]]) * (s->x - (unsigned long)msx[t[4]]) +
                           (s->y - (unsigned long)msy[t[4]]) * (s->y - (unsigned long)msy[t[4]])) <
                    (128 * 128))
                    t[0] += 1ul;
            } else if (t[0] == 9)
                t[0] = 0;

            setsprite(msy[t[4] + 2], s->x, s->y, s->z - (34ul << 8));

            if (s->owner != -1) {
                p = findplayer(s, &x);

                j = ifhitbyweapon(i);
                if (j >= 0) {
                    if (s->owner == -2 && ps[p].on_crane == i)
                        ps[p].on_crane = -1;
                    s->owner = -1;
                    s->picnum = CRANE;
                    goto next_sprite;
                }

                if (s->owner >= 0) {
                    setsprite(s->owner, s->x, s->y, s->z);

                    hittype[s->owner].bposx = s->x;
                    hittype[s->owner].bposy = s->y;
                    hittype[s->owner].bposz = s->z;

                    s->zvel = 0;
                }
            }

            goto next_sprite;
        }

        if (sprite[i].picnum >= WATERFOUNTAIN && sprite[i].picnum <= WATERFOUNTAIN + 3) {
            if (t[0] > 0) {
                if (t[0] < 20) {
                    t[0] += 1ul;

                    s->picnum++;

                    if (s->picnum == (WATERFOUNTAIN + 3))
                        s->picnum = WATERFOUNTAIN + 1;
                } else {
                    p = findplayer(s, &x);

                    if (x > 512) {
                        t[0] = 0;
                        s->picnum = WATERFOUNTAIN;
                    } else
                        t[0] = 1;
                }
            }
            goto next_sprite;
        }

        if (s->picnum == BOX || s->picnum == TREE1 || s->picnum == TREE2 || s->picnum == TIRE ||
            s->picnum == CONE) {
            if (hittype[i].temp_data[0] == 1) {
                hittype[i].temp_data[1] += 1ul;
                if ((hittype[i].temp_data[1] & 3) > 0)
                    goto next_sprite;

                if (s->picnum == TIRE && hittype[i].temp_data[1] == 32) {
                    s->cstat = 0;
                    j = spawn(i, BLOODPOOL);
                    sprite[j].shade = 127;
                } else {
                    if (s->shade < 64)
                        s->shade++;
                    else {
                        deletesprite(i);
                        goto next_sprite;
                    }
                }

                /* EPB tests both dimensions but writes back only the new height. */
                j = s->xrepeat - (krand() & 7);
                if (j < 10) {
                    deletesprite(i);
                    goto next_sprite;
                }

                j = s->yrepeat - (krand() & 7);
                if (j < 4) {
                    deletesprite(i);
                    goto next_sprite;
                }
                s->yrepeat = j;
            }
            if (s->picnum == BOX) {
                makeitfall(i);
                hittype[i].ceilingz = sector[s->sectnum].ceilingz;
            }
            goto next_sprite;
        }

        /* Arm at tick 32, then rescan the beam every tick. The last
         * segment keeps its original width even for a short distance. */
        if (s->picnum == TRIPBOMB) {
            if (hittype[i].temp_data[2] > 0) {
                hittype[i].temp_data[2]--;
                if (hittype[i].temp_data[2] == 8) {
                    play_sprite_sound(LASERTRIP_EXPLODE, i);
                    for (j = 0; j < 5; j++)
                        RANDOM_SCRAP(s, i);
                    x = s->extra;
                    hitradius(i, tripbombblastradius, x >> 2, x >> 1, x - (x >> 2), x);

                    j = spawn(i, EXPLOSION2);
                    sprite[j].ang = s->ang;
                    sprite[j].xvel = 348;
                    ssp(j, CLIPMASK0);

                    j = headspritestat[5];
                    while (j >= 0) {
                        if (sprite[j].picnum == LASERLINE && s->hitag == sprite[j].hitag)
                            sprite[j].xrepeat = sprite[j].yrepeat = 0;
                        j = nextspritestat[j];
                    }
                    deletesprite(i);
                    goto next_sprite;
                }
                goto next_sprite;
            } else {
                x = s->extra;
                s->extra = 1;
                phase = s->ang;
                j = ifhitbyweapon(i);
                if (j >= 0) {
                    hittype[i].temp_data[2] = 16;
                }
                s->extra = x;
                s->ang = phase;
            }

            if (hittype[i].temp_data[0] < 32) {
                p = findplayer(s, &x);
                if (x > 768)
                    hittype[i].temp_data[0]++;
                else if (hittype[i].temp_data[0] > 16)
                    hittype[i].temp_data[0]++;
            }
            if (hittype[i].temp_data[0] == 32) {
                phase = s->ang;
                s->ang = hittype[i].temp_data[5];

                hittype[i].temp_data[3] = s->x;
                hittype[i].temp_data[4] = s->y;
                s->x += (unsigned long)(sintable[(hittype[i].temp_data[5] + 512ul) & 2047] >> 9);
                s->y += (unsigned long)(sintable[(hittype[i].temp_data[5]) & 2047] >> 9);
                s->z -= (3ul << 8);
                setsprite(i, s->x, s->y, s->z);

                x = hitasprite(i, &m);

                hittype[i].lastvx = x;

                s->ang = phase;

                while (x > 0) {
                    j = spawn(i, LASERLINE);
                    setsprite(j, sprite[j].x, sprite[j].y, sprite[j].z);
                    sprite[j].hitag = s->hitag;
                    hittype[j].temp_data[1] = sprite[j].z;

                    s->x +=
                        (unsigned long)(sintable[(hittype[i].temp_data[5] + 512ul) & 2047] >> 4);
                    s->y += (unsigned long)(sintable[(hittype[i].temp_data[5]) & 2047] >> 4);

                    if (x < 1024)
                        break;
                    x -= 1024;
                }

                hittype[i].temp_data[0]++;
                s->x = hittype[i].temp_data[3];
                s->y = hittype[i].temp_data[4];
                s->z += (3ul << 8);
                setsprite(i, s->x, s->y, s->z);
                hittype[i].temp_data[3] = 0;
                if (m >= 0) {
                    hittype[i].temp_data[2] = 13;
                    play_sprite_sound(LASERTRIP_ARMING, i);
                } else
                    hittype[i].temp_data[2] = 0;
            }
            if (hittype[i].temp_data[0] == 33) {
                hittype[i].temp_data[1] += 1ul;

                hittype[i].temp_data[3] = s->x;
                hittype[i].temp_data[4] = s->y;
                s->x += (unsigned long)(sintable[(hittype[i].temp_data[5] + 512ul) & 2047] >> 9);
                s->y += (unsigned long)(sintable[(hittype[i].temp_data[5]) & 2047] >> 9);
                s->z -= (3ul << 8);
                setsprite(i, s->x, s->y, s->z);

                x = hitasprite(i, &m);

                s->x = hittype[i].temp_data[3];
                s->y = hittype[i].temp_data[4];
                s->z += (3ul << 8);
                setsprite(i, s->x, s->y, s->z);

                if (hittype[i].lastvx != x) {
                    hittype[i].temp_data[2] = 13;
                    play_sprite_sound(LASERTRIP_ARMING, i);
                }
            }
            goto next_sprite;
        }

        if (s->picnum >= CRACK1 && s->picnum <= CRACK4) {
            if (s->hitag > 0) {
                t[0] = s->cstat;
                t[1] = s->ang;
                j = ifhitbyweapon(i);
                if (j == FIREEXT || j == RPG || j == RADIUSEXPLOSION || j == SEENINE ||
                    j == OOZFILTER) {
                    j = headspritestat[6];
                    while (j >= 0) {
                        if (s->hitag == sprite[j].hitag &&
                            (sprite[j].picnum == OOZFILTER || sprite[j].picnum == SEENINE))
                            if (sprite[j].shade != -32)
                                sprite[j].shade = -32;
                        j = nextspritestat[j];
                    }

                    goto detonate;
                } else {
                    s->cstat = t[0];
                    s->ang = t[1];
                    s->extra = 0;
                }
            }
            goto next_sprite;
        }

        if (s->picnum == FIREEXT) {
            j = ifhitbyweapon(i);
            if (j == -1)
                goto next_sprite;

            for (k = 0; k < 16; k++) {
                j = EGS(sprite[i].sectnum, sprite[i].x, sprite[i].y,
                        sprite[i].z - (unsigned long)(krand() % (48 << 8)), SCRAP3 + (krand() & 3),
                        -8, 48, 48, krand() & 2047, (krand() & 63) + 64,
                        -(krand() & 4095) - (sprite[i].zvel >> 2), i, 5);
                sprite[j].pal = 2;
            }

            spawn(i, EXPLOSION2);
            play_sprite_sound(PIPEBOMB_EXPLODE, i);
            play_sprite_sound(GLASS_HEAVYBREAK, i);

            if (s->hitag > 0) {
                j = headspritestat[6];
                while (j >= 0) {
                    if (s->hitag == sprite[j].hitag &&
                        (sprite[j].picnum == OOZFILTER || sprite[j].picnum == SEENINE))
                        if (sprite[j].shade != -32)
                            sprite[j].shade = -32;
                    j = nextspritestat[j];
                }

                x = s->extra;
                spawn(i, EXPLOSION2);
                hitradius(i, pipebombblastradius, x >> 2, x - (x >> 1), x - (x >> 2), x);
                play_sprite_sound(PIPEBOMB_EXPLODE, i);

                goto detonate;
            } else {
                hitradius(i, seenineblastradius, 10, 15, 20, 25);
                deletesprite(i);
                goto next_sprite;
            }
            goto next_sprite;
        }

        if (s->picnum == OOZFILTER || s->picnum == SEENINE || s->picnum == SEENINEDEAD ||
            s->picnum == (SEENINEDEAD + 1)) {
            if (s->shade != -32 && s->shade != -33) {
                if (s->xrepeat)
                    j = (ifhitbyweapon(i) >= 0);
                else
                    j = 0;

                if (j || s->shade == -31) {
                    if (j)
                        s->lotag = 0;

                    t[3] = 1;

                    j = headspritestat[6];
                    while (j >= 0) {
                        if (s->hitag == sprite[j].hitag &&
                            (sprite[j].picnum == SEENINE || sprite[j].picnum == OOZFILTER))
                            sprite[j].shade = -32;
                        j = nextspritestat[j];
                    }
                }
            } else {
                if (s->shade == -32) {
                    if (s->lotag > 0) {
                        s->lotag -= 3;
                        if (s->lotag <= 0)
                            s->lotag = -99;
                    } else
                        s->shade = -33;
                } else {
                    if (s->xrepeat > 0) {
                        hittype[i].temp_data[2]++;
                        if (hittype[i].temp_data[2] == 3) {
                            if (s->picnum == OOZFILTER) {
                                hittype[i].temp_data[2] = 0;
                                goto detonate;
                            }
                            if (s->picnum != (SEENINEDEAD + 1)) {
                                hittype[i].temp_data[2] = 0;

                                if (s->picnum == SEENINEDEAD)
                                    s->picnum++;
                                else if (s->picnum == SEENINE)
                                    s->picnum = SEENINEDEAD;
                            } else
                                goto detonate;
                        }
                        goto next_sprite;
                    }

                detonate:

                    earthquaketime = 16;

                    j = headspritestat[3];
                    while (j >= 0) {
                        if (s->hitag == sprite[j].hitag) {
                            if (sprite[j].lotag == 13) {
                                if (hittype[j].temp_data[2] == 0)
                                    hittype[j].temp_data[2] = 1;
                            } else if (sprite[j].lotag == 8)
                                hittype[j].temp_data[4] = 1;
                            else if (sprite[j].lotag == 18) {
                                if (hittype[j].temp_data[0] == 0)
                                    hittype[j].temp_data[0] = 1;
                            } else if (sprite[j].lotag == 21)
                                hittype[j].temp_data[0] = 1;
                        }
                        j = nextspritestat[j];
                    }

                    s->z -= (32ul << 8);

                    if ((t[3] == 1 && s->xrepeat) || s->lotag == -99) {
                        x = s->extra;
                        spawn(i, EXPLOSION2);
                        hitradius(i, seenineblastradius, x >> 2, x - (x >> 1), x - (x >> 2), x);
                        play_sprite_sound(PIPEBOMB_EXPLODE, i);
                    }

                    if (s->xrepeat)
                        for (x = 0; x < 8; x++)
                            RANDOM_SCRAP(s, i);

                    deletesprite(i);
                    goto next_sprite;
                }
            }
            goto next_sprite;
        }

        /* A triggered master switch counts down before arming every
         * matching effector in its own sector. */
        if (s->picnum == MASTERSWITCH) {
            if (s->yvel == 1) {
                s->hitag--;
                if (s->hitag <= 0) {
                    operatesectors(sect, i);

                    j = headspritesect[sect];
                    while (j >= 0) {
                        if (sprite[j].statnum == 3) {
                            switch (sprite[j].lotag) {
                            case 2:
                            case 21:
                            case 31:
                            case 32:
                            case 36:
                                hittype[j].temp_data[0] = 1;
                                break;
                            case 3:
                                hittype[j].temp_data[4] = 1;
                                break;
                            }
                        } else if (sprite[j].statnum == 6) {
                            switch (sprite[j].picnum) {
                            case SEENINE:
                            case OOZFILTER:
                                sprite[j].shade = -31;
                                break;
                            }
                        }
                        j = nextspritesect[j];
                    }
                    deletesprite(i);
                    goto next_sprite;
                }
            }
            goto next_sprite;
        }

        switch (s->picnum) {
        case VIEWSCREEN:
        case VIEWSCREEN2:

            if (s->xrepeat == 0) {
                deletesprite(i);
                goto next_sprite;
            }

            p = findplayer(s, &x);

            if (x < 2048) {
                if (sprite[i].yvel == 1)
                    camsprite = i;
            } else if (camsprite != -1 && hittype[i].temp_data[0] == 1) {
                camsprite = -1;
                hittype[i].temp_data[0] = 0;
                loadtile(s->picnum);
            }

            goto next_sprite;

        case TRASH:

            if (s->xvel == 0)
                s->xvel = 1;
            if (ssp(i, CLIPMASK0)) {
                makeitfall(i);
                if (krand() & 1)
                    s->zvel -= 256;
                if (klabs(s->xvel) < 48)
                    s->xvel += (krand() & 3);
            } else {
                deletesprite(i);
                goto next_sprite;
            }
            break;

        case SIDEBOLT1:
        case SIDEBOLT1 + 1:
        case SIDEBOLT1 + 2:
        case SIDEBOLT1 + 3:
            p = findplayer(s, &x);
            if (x > 20480)
                goto next_sprite;

        side_bolt_timer:
            if (t[2]) {
                t[2] -= 1ul;
                goto next_sprite;
            }
            if ((s->xrepeat | s->yrepeat) == 0) {
                s->xrepeat = t[0];
                s->yrepeat = t[1];
            }
            if ((krand() & 8) == 0) {
                t[0] = s->xrepeat;
                t[1] = s->yrepeat;
                t[2] = global_random & 4;
                s->xrepeat = s->yrepeat = 0;
                goto side_bolt_timer;
            }
            s->picnum++;

            /* The saved angle or flicker phase occupies ESP+8. */
            if (FRAME_BYTE(phase) & 1)
                s->cstat ^= 2;

            if ((krand() & 1) && sector[sect].floorpicnum == HURTRAIL)
                play_sprite_sound(SHORT_CIRCUIT, i);

            if (s->picnum == SIDEBOLT1 + 4)
                s->picnum = SIDEBOLT1;

            goto next_sprite;

        case BOLT1:
        case BOLT1 + 1:
        case BOLT1 + 2:
        case BOLT1 + 3:
            p = findplayer(s, &x);
            if (x > 20480)
                goto next_sprite;

            if (t[3] == 0)
                t[3] = sector[sect].floorshade;

        bolt_timer:
            if (t[2]) {
                t[2] -= 1ul;
                sector[sect].floorshade = 20;
                sector[sect].ceilingshade = 20;
                goto next_sprite;
            }
            if ((s->xrepeat | s->yrepeat) == 0) {
                s->xrepeat = t[0];
                s->yrepeat = t[1];
            } else if ((krand() & 8) == 0) {
                t[0] = s->xrepeat;
                t[1] = s->yrepeat;
                t[2] = global_random & 4;
                s->xrepeat = s->yrepeat = 0;
                goto bolt_timer;
            }
            s->picnum++;

            phase = global_random & 7;
            s->xrepeat = phase + 8;

            if (phase & 1)
                s->cstat ^= 2;

            if (s->picnum == (BOLT1 + 1) && (krand() & 7) == 0 &&
                sector[sect].floorpicnum == HURTRAIL)
                play_sprite_sound(SHORT_CIRCUIT, i);

            if (s->picnum == BOLT1 + 4)
                s->picnum = BOLT1;

            if (s->picnum & 1) {
                sector[sect].floorshade = 0;
                sector[sect].ceilingshade = 0;
            } else {
                sector[sect].floorshade = 20;
                sector[sect].ceilingshade = 20;
            }
            goto next_sprite;

        case WATERDRIP:

            if (t[1]) {
                t[1] -= 1ul;
                if (t[1] == 0)
                    s->cstat &= 32767;
            } else {
                makeitfall(i);
                ssp(i, CLIPMASK0);
                if (s->xvel > 0)
                    s->xvel -= 2;

                if (s->zvel == 0) {
                    s->cstat |= 32768;

                    if (s->pal != 2 && s->hitag == 0)
                        play_sprite_sound(SOMETHING_DRIPPING, i);

                    if (sprite[s->owner].picnum != WATERDRIP) {
                        deletesprite(i);
                        goto next_sprite;
                    } else {
                        hittype[i].bposz = s->z = t[0];
                        t[1] = 48 + (krand() & 31);
                    }
                }
            }

            goto next_sprite;

        case DOORSHOCK:
            /* Build still takes the distance. EPB leaves both repeat values alone. */
            j = klabs((long)(sector[sect].ceilingz - (unsigned long)sector[sect].floorz)) >> 9;
            s->z = sector[sect].floorz;
            goto next_sprite;

        case TOUCHPLATE:
            /* An active plate moves the floor and carries its player.
             * Otherwise a new press can reverse all plates with this lotag. */
            if (t[1] == 1 && s->hitag >= 0) {
                x = sector[sect].floorz;

                if (t[3] == 1) {
                    if (x >= t[2]) {
                        sector[sect].floorz = x;
                        t[1] = 0;
                    } else {
                        sector[sect].floorz += (unsigned long)sector[sect].extra;
                        p = checkcursectnums(sect);
                        if (p >= 0)
                            ps[p].posz += (unsigned long)sector[sect].extra;
                    }
                } else {
                    if (x <= s->z) {
                        sector[sect].floorz = s->z;
                        t[1] = 0;
                    } else {
                        sector[sect].floorz -= (unsigned long)sector[sect].extra;
                        p = checkcursectnums(sect);
                        if (p >= 0)
                            ps[p].posz -= (unsigned long)sector[sect].extra;
                    }
                }
                goto next_sprite;
            }

            if (t[5] == 1)
                goto next_sprite;

            p = checkcursectnums(sect);
            if (p >= 0 && (ps[p].on_ground || s->ang == 512)) {
                if (t[0] == 0 && !check_activator_motion(s->lotag)) {
                    t[0] = 1;
                    t[1] = 1;
                    t[3] = !t[3];
                    operatemasterswitches(s->lotag);
                    operateactivators(s->lotag, p);
                    if (s->hitag > 0) {
                        s->hitag--;
                        if (s->hitag == 0)
                            t[5] = 1;
                    }
                }
            } else
                t[0] = 0;

            if (t[1] == 1) {
                j = headspritestat[6];
                while (j >= 0) {
                    if (j != i && sprite[j].picnum == TOUCHPLATE && sprite[j].lotag == s->lotag) {
                        hittype[j].temp_data[1] = 1;
                        hittype[j].temp_data[3] = t[3];
                    }
                    j = nextspritestat[j];
                }
            }
            goto next_sprite;

        case CANWITHSOMETHING:
        case CANWITHSOMETHING2:
        case CANWITHSOMETHING3:
        case CANWITHSOMETHING4:
            makeitfall(i);
            j = ifhitbyweapon(i);
            if (j >= 0) {
                for (j = 0; j < 10; j++)
                    RANDOM_SCRAP(s, i);

                if (s->lotag)
                    spawn(i, s->lotag);

                deletesprite(i);
                goto next_sprite;
            }
            goto next_sprite;

        case EXPLODINGBARREL:
        case WOODENHORSE:
        case HORSEONSIDE:
        case FLOORFLAME:
        case FIREBARREL:
        case FIREVASE:
        case NUKEBARREL:
        case NUKEBARRELDENTED:
        case NUKEBARRELLEAKED:
        case TOILETWATER:
        case RUBBERCAN:
        case STEAM:
        case CEILINGSTEAM:
            p = findplayer(s, &x);
            execute(i, p, x);
            goto next_sprite;
        /* Keep the separate donor case. Watcom shares the tail after allocation. */
        case WATERBUBBLEMAKER:
            p = findplayer(s, &x);
            execute(i, p, x);
            goto next_sprite;
        }

    next_sprite:
        i = nexti;
    }
}

/* Reflect velocity about the sloped ceiling or floor. Build's angle
 * table uses 2,048 steps per turn. The normal's vertical component is
 * fixed at 4,096, and the doubled projection has 16 fractional bits. */
void bounce(short i)
{
    long k, l, angle, nx, ny, nz, vx, vy, vz;
    short sect;
    spritetype *s = &sprite[i];

    vx = mulscale10(s->xvel, sintable[(s->ang + 512) & 2047]);
    vy = mulscale10(s->xvel, sintable[s->ang & 2047]);
    vz = s->zvel;

    sect = s->sectnum;
    /* k and l first identify the sector's reference wall and endpoint. */
    k = sector[sect].wallptr;
    l = wall[k].point2;
    angle = getangle(wall[l].x - (unsigned long)wall[k].x,
                     wall[l].y - (unsigned long)wall[k].y);

    if (s->z < ((long)(hittype[i].floorz + (unsigned long)hittype[i].ceilingz) >> 1))
        k = sector[sect].ceilingheinum;
    else
        k = sector[sect].floorheinum;

    nx = mulscale14(k, sintable[angle & 2047]);
    ny = mulscale14(k, sintable[(angle + 1536ul) & 2047]);
    nz = 4096;

    /* Reuse the wall temporaries for the dot product and squared normal. */
    k = (unsigned long)vx * nx + (unsigned long)vy * ny + (unsigned long)vz * nz;
    l = (unsigned long)nx * nx + (unsigned long)ny * ny + (unsigned long)nz * nz;
    if ((klabs(k) >> 14) < l) {
        k = divscale17(k, l);
        vx -= (unsigned long)mulscale16(nx, k);
        vy -= (unsigned long)mulscale16(ny, k);
        vz -= (unsigned long)mulscale16(nz, k);
    }

    s->zvel = vz;
    s->xvel = ksqrt(dmulscale8(vx, vx, vy, vy));
    s->ang = getangle(vx, vy);
}

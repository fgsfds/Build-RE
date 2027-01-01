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
//-------------------------------------------------------------------------

/* EPB version of the actor helpers in ACTORS.C. See BUILD-SOURCE-REFERENCES.md.
 * Watcom evaluates the stacked arguments right to left before preparing
 * the four register arguments. The order of the krand calls is observable.
 * Unsigned operations preserve the 32-bit wrap of coordinates and impulses. */
#include "actors.h"

#define MAXSTATUS 1024

/* The tile names follow the donor. Both EPB releases use 532 for APLAYER. */
#define MUSICANDSFX 5
#define RESPAWN 9
#define HEAVYHBOMB 26
#define APLAYER 532
#define HYDRENT 981
#define MONEY 1233
#define FREEZEBLAST 1641
#define SHRINKSPARK 1646
#define COMMANDER 1920
#define RECON 1960
#define JIBS2 2250
#define MAIL 4410
#define PAPER 4460

extern short spriteq[], spriteqloc, spriteqamount;
extern short numcyclers, cyclers[][6];
extern char god;
extern long coop, ffire;

extern int movesprite(short, long, long, long, unsigned long);
extern long getflorzofslope(short, long, long);
extern void setinterpolation(long *);
extern void stopinterpolation(long *);
extern void rotatepoint(long, long, long, long, long, long *, long *);
extern void dragpoint(short, long, long);
extern void updatesector(long, long, short *);
extern int cansee(long, long, long, short, long, long, long, short);
extern int changespritestat(short, short);
extern void check_fta_sounds(short);

/* These callers test AX at the sprite_actor entry. On its false path,
 * the zero actor flag is still in AH when AL is cleared. */
extern short badguy(spritetype *);

extern short otherp, max_player_health;
extern long multimode;
extern short findotherplayer(short, long *);
extern short getincangle(short, short);

extern long SoundToggle, AmbienceToggle, NumVoices;
extern short screenpeek, connecthead, connectpoint2[], myconnectindex;
extern unsigned char soundm[NUM_SOUNDS], soundpr[NUM_SOUNDS];
extern long numenvsnds;
extern long ldist(spritetype *, spritetype *);
extern long dist(spritetype *, spritetype *);
extern void FX_SetReverb(int);
extern void FX_SetReverbDelay(int);
extern int FX_VoiceAvailable(int);
extern void stopenvsound(short, short);
extern void sound(short);

short ssp(short i, unsigned long cliptype)
{
    spritetype *s;
    long movetype;

    s = &sprite[i];

    movetype = movesprite(i, (s->xvel * (sintable[(s->ang + 512) & 2047])) >> 14,
                          (s->xvel * (sintable[s->ang & 2047])) >> 14, s->zvel, cliptype);

    return (movetype == 0);
}

void insertspriteq(short i)
{
    if (spriteqamount > 0) {
        if (spriteq[spriteqloc] >= 0)
            sprite[spriteq[spriteqloc]].xrepeat = 0;
        spriteq[spriteqloc] = i;
        spriteqloc = (spriteqloc + 1) % spriteqamount;
    } else
        sprite[i].xrepeat = sprite[i].yrepeat = 0;
}

void lotsofmoney(spritetype *s, short n)
{
    short i, j;
    for (i = n; i > 0; i--) {
        j = EGS(s->sectnum, s->x, s->y, s->z - (unsigned long)(krand() % (47 << 8)), MONEY, -32, 8,
                8, krand() & 2047, 0, 0, 0, 5);
        sprite[j].cstat = krand() & 12;
    }
}

void lotsofmail(spritetype *s, short n)
{
    short i, j;
    for (i = n; i > 0; i--) {
        j = EGS(s->sectnum, s->x, s->y, s->z - (unsigned long)(krand() % (47 << 8)), MAIL, -32, 8,
                8, krand() & 2047, 0, 0, 0, 5);
        sprite[j].cstat = krand() & 12;
    }
}

void lotsofpaper(spritetype *s, short n)
{
    short i, j;
    for (i = n; i > 0; i--) {
        j = EGS(s->sectnum, s->x, s->y, s->z - (unsigned long)(krand() % (47 << 8)), PAPER, -32, 8,
                8, krand() & 2047, 0, 0, 0, 5);
        sprite[j].cstat = krand() & 12;
    }
}

void guts(spritetype *s, short gtype, short n, short p)
{
    long gutz, floorz;
    short i, a, j;
    char sx, sy;
    signed char pal;

    if (badguy(s) && s->xrepeat < 16)
        sx = sy = 8;
    else
        sx = sy = 32;

    gutz = s->z - (8ul << 8);
    floorz = getflorzofslope(s->sectnum, s->x, s->y);

    if (gutz > ((long)(floorz - (8ul << 8))))
        gutz = (long)(floorz - (8ul << 8));

    if (s->picnum == COMMANDER)
        gutz -= (24ul << 8);

    if (badguy(s) && s->pal == 6)
        pal = 6;
    else
        pal = 0;

    for (j = 0; j < n; j++) {
        a = krand() & 2047;
        i = EGS(s->sectnum, s->x + (unsigned long)(krand() & 255) - 128,
                s->y + (unsigned long)(krand() & 255) - 128, gutz - (unsigned long)(krand() & 8191),
                gtype, -32, sx, sy, a, 48 + (krand() & 31), -512 - (krand() & 2047), ps[p].i, 5);
        if (sprite[i].picnum == JIBS2) {
            sprite[i].xrepeat >>= 2;
            sprite[i].yrepeat >>= 2;
        }
        if (pal == 6)
            sprite[i].pal = 6;
    }
}

void gutsdir(spritetype *s, short gtype, short n, short p)
{
    long gutz, floorz;
    short a, j;
    char sx, sy;

    if (badguy(s) && s->xrepeat < 16)
        sx = sy = 8;
    else
        sx = sy = 32;

    gutz = s->z - (8ul << 8);
    floorz = getflorzofslope(s->sectnum, s->x, s->y);

    if (gutz > ((long)(floorz - (8ul << 8))))
        gutz = (long)(floorz - (8ul << 8));

    if (s->picnum == COMMANDER)
        gutz -= (24ul << 8);

    for (j = 0; j < n; j++) {
        a = krand() & 2047;
        EGS(s->sectnum, s->x, s->y, gutz, gtype, -32, sx, sy, a, 256 + (krand() & 127),
            -512 - (krand() & 2047), ps[p].i, 5);
    }
}

void setsectinterpolate(short i)
{
    long j, k, startwall, endwall;

    startwall = sector[sprite[i].sectnum].wallptr;
    endwall = startwall + sector[sprite[i].sectnum].wallnum;

    for (j = startwall; j < endwall; j++) {
        setinterpolation(&wall[j].x);
        setinterpolation(&wall[j].y);
        k = wall[j].nextwall;
        if (k >= 0) {
            setinterpolation(&wall[k].x);
            setinterpolation(&wall[k].y);
            k = wall[k].point2;
            setinterpolation(&wall[k].x);
            setinterpolation(&wall[k].y);
        }
    }
}

void clearsectinterpolate(short i)
{
    short j, startwall, endwall;

    startwall = sector[sprite[i].sectnum].wallptr;
    endwall = startwall + sector[sprite[i].sectnum].wallnum;
    for (j = startwall; j < endwall; j++) {
        stopinterpolation(&wall[j].x);
        stopinterpolation(&wall[j].y);
        if (wall[j].nextwall >= 0) {
            stopinterpolation(&wall[wall[j].nextwall].x);
            stopinterpolation(&wall[wall[j].nextwall].y);
        }
    }
}

void ms(short i)
{
    /* Each moving sector keeps an index into the original wall offsets and a rotation. */

    short startwall, endwall, x;
    long tx, ty, j, k;
    spritetype *s;

    s = &sprite[i];

    s->x += (unsigned long)((s->xvel * (sintable[(s->ang + 512) & 2047])) >> 14);
    s->y += (unsigned long)((s->xvel * (sintable[s->ang & 2047])) >> 14);

    j = hittype[i].temp_data[1];
    k = hittype[i].temp_data[2];

    startwall = sector[s->sectnum].wallptr;
    endwall = startwall + sector[s->sectnum].wallnum;
    for (x = startwall; x < endwall; x++) {
        rotatepoint(0, 0, msx[j], msy[j], k & 2047, &tx, &ty);

        dragpoint(x, s->x + (unsigned long)tx, s->y + (unsigned long)ty);

        j++;
    }
}

void movefta(void)
{
    long x, px, py, sx, sy;
    short i, j, p, psect, ssect, nexti;
    spritetype *s;

    i = headspritestat[2];
    while (i >= 0) {
        nexti = nextspritestat[i];

        s = &sprite[i];
        p = findplayer(s, &x);

        ssect = psect = s->sectnum;

        if (sprite[ps[p].i].extra > 0) {
            if (x < 30000) {
                hittype[i].timetosleep++;
                if (hittype[i].timetosleep >= (x >> 8)) {
                    if (badguy(s)) {
                        px = ps[p].oposx + 64ul - (krand() & 127);
                        py = ps[p].oposy + 64ul - (krand() & 127);
                        updatesector(px, py, &psect);
                        if (psect == -1) {
                            i = nexti;
                            continue;
                        }
                        sx = s->x + 64ul - (krand() & 127);
                        sy = s->y + 64ul - (krand() & 127);
                        /* EPB reuses the player probe coordinates for both sector queries. */
                        updatesector(px, py, &ssect);
                        if (ssect == -1) {
                            i = nexti;
                            continue;
                        }
                        j = cansee(sx, sy, s->z - (unsigned long)(krand() % (52 << 8)), s->sectnum,
                                   px, py, ps[p].oposz - (unsigned long)(krand() % (32 << 8)),
                                   ps[p].cursectnum);
                    } else
                        j = cansee(s->x, s->y, s->z - ((krand() & 31ul) << 8), s->sectnum,
                                   ps[p].oposx, ps[p].oposy, ps[p].oposz - ((krand() & 31ul) << 8),
                                   ps[p].cursectnum);

                    if (j)
                        switch (s->picnum) {
                        case RUBBERCAN:
                        case EXPLODINGBARREL:
                        case WOODENHORSE:
                        case HORSEONSIDE:
                        case CANWITHSOMETHING:
                        case CANWITHSOMETHING2:
                        case CANWITHSOMETHING3:
                        case CANWITHSOMETHING4:
                        case FIREBARREL:
                        case FIREVASE:
                        case NUKEBARREL:
                        case NUKEBARRELDENTED:
                        case NUKEBARRELLEAKED:
                        case TRIPBOMB:
                            if (sector[s->sectnum].ceilingstat & 1)
                                s->shade = sector[s->sectnum].ceilingshade;
                            else
                                s->shade = sector[s->sectnum].floorshade;

                            hittype[i].timetosleep = 0;
                            changespritestat(i, 6);
                            break;
                        default:
                            hittype[i].timetosleep = 0;
                            check_fta_sounds(i);
                            changespritestat(i, 1);
                            break;
                        }
                    else
                        hittype[i].timetosleep = 0;
                }
            }
            if (badguy(s)) {
                if (sector[s->sectnum].ceilingstat & 1)
                    s->shade = sector[s->sectnum].ceilingshade;
                else
                    s->shade = sector[s->sectnum].floorshade;
            }
        }
        i = nexti;
    }
}

short ifhitsectors(short sectnum)
{
    short i;

    i = headspritestat[5];
    while (i >= 0) {
        if (sprite[i].picnum == EXPLOSION2 && sectnum == sprite[i].sectnum)
            return i;
        i = nextspritestat[i];
    }
    return -1;
}

short ifhitbyweapon(short sn)
{
    short j, p;
    spritetype *npc;

    if (hittype[sn].extra >= 0) {
        if (sprite[sn].extra >= 0) {
            npc = &sprite[sn];

            if (npc->picnum == APLAYER) {
                if (god && hittype[sn].picnum != SHRINKSPARK)
                    return -1;

                p = npc->yvel;
                j = hittype[sn].owner;

                if (j >= 0 && sprite[j].picnum == APLAYER && coop == 1 && ffire == 0)
                    return -1;

                npc->extra -= hittype[sn].extra;

                if (j >= 0) {
                    if (npc->extra <= 0 && hittype[sn].picnum != FREEZEBLAST) {
                        npc->extra = 0;

                        ps[p].wackedbyactor = j;

                        if (sprite[hittype[sn].owner].picnum == APLAYER &&
                            p != sprite[hittype[sn].owner].yvel) {
                            /* yvel contains the player ID. */
                            ps[p].frag_ps = sprite[j].yvel;
                        }

                        hittype[sn].owner = ps[p].i;
                    }
                }

                switch (hittype[sn].picnum) {
                case RADIUSEXPLOSION:
                case RPG:
                case HYDRENT:
                case HEAVYHBOMB:
                case SEENINE:
                case OOZFILTER:
                case EXPLODINGBARREL:
                    ps[p].posxv += (unsigned long)hittype[sn].extra *
                                       (sintable[(hittype[sn].ang + 512) & 2047])
                                   << 2;
                    ps[p].posyv +=
                        (unsigned long)hittype[sn].extra * (sintable[hittype[sn].ang & 2047]) << 2;
                    break;
                default:
                    ps[p].posxv += (unsigned long)hittype[sn].extra *
                                       (sintable[(hittype[sn].ang + 512) & 2047])
                                   << 1;
                    ps[p].posyv +=
                        (unsigned long)hittype[sn].extra * (sintable[hittype[sn].ang & 2047]) << 1;
                    break;
                }
            } else {
                if (hittype[sn].extra == 0 && hittype[sn].picnum == SHRINKSPARK &&
                    npc->xrepeat < 24)
                    return -1;

                npc->extra -= hittype[sn].extra;
                if (npc->picnum != RECON && npc->owner >= 0 &&
                    sprite[npc->owner].statnum < MAXSTATUS)
                    npc->owner = hittype[sn].owner;
            }

            hittype[sn].extra = -1;
            return hittype[sn].picnum;
        }
    }

    hittype[sn].extra = -1;
    return -1;
}

void movecyclers(void)
{
    short q, j, x, t, s, *c;
    walltype *wal;
    char cshade;

    for (q = numcyclers - 1; q >= 0; q--) {

        c = &cyclers[q][0];
        s = c[0];

        t = c[3];
        j = t + (sintable[c[1] & 2047] >> 10);
        cshade = c[2];

        if (j < cshade)
            j = cshade;
        else if (j > t)
            j = t;

        c[1] += sector[s].extra;
        if (c[5]) {
            wal = &wall[sector[s].wallptr];
            for (x = sector[s].wallnum; x > 0; x--, wal++)
                if (wal->hitag != 1) {
                    wal->shade = j;

                    if ((wal->cstat & 2) && wal->nextwall >= 0)
                        wall[wal->nextwall].shade = j;
                }
            sector[s].floorshade = sector[s].ceilingshade = j;
        }
    }
}

void movedummyplayers(void)
{
    short i, p, nexti;

    i = headspritestat[13];
    while (i >= 0) {
        nexti = nextspritestat[i];

        p = sprite[sprite[i].owner].yvel;

        if (ps[p].on_crane >= 0 || sector[ps[p].cursectnum].lotag != 1 ||
            sprite[ps[p].i].extra <= 0) {
            ps[p].dummyplayersprite = -1;
            deletesprite(i);
            goto next_player;
        } else {
            if (ps[p].on_ground && ps[p].on_warping_sector == 1 &&
                sector[ps[p].cursectnum].lotag == 1) {
                sprite[i].cstat = 257;
                sprite[i].z = sector[sprite[i].sectnum].ceilingz + (27ul << 8);
                sprite[i].ang = ps[p].ang;
                if (hittype[i].temp_data[0] == 8)
                    hittype[i].temp_data[0] = 0;
                else
                    hittype[i].temp_data[0] += 1ul;
            } else {
                if (sector[sprite[i].sectnum].lotag != 2)
                    sprite[i].z = sector[sprite[i].sectnum].floorz;
                sprite[i].cstat = (short)32768;
            }
        }

        sprite[i].x += ((unsigned long)ps[p].posx - ps[p].oposx);
        sprite[i].y += ((unsigned long)ps[p].posy - ps[p].oposy);
        setsprite(i, sprite[i].x, sprite[i].y, sprite[i].z);

    next_player:
        i = nexti;
    }
}

/* moveplayers and movedummyplayers share a return in both releases. */
void moveplayers(void)
{
    short i, nexti;
    long otherx;
    spritetype *s;
    struct Player *p;

    i = headspritestat[10];
    while (i >= 0) {
        nexti = nextspritestat[i];

        s = &sprite[i];
        p = &ps[s->yvel];
        if (s->owner >= 0) {
            if (p->newowner >= 0) { /* Looking through the camera. */
                s->x = p->oposx;
                s->y = p->oposy;
                hittype[i].bposz = s->z = p->oposz + (38ul << 8);
                s->ang = p->oang;
                setsprite(i, s->x, s->y, s->z);
            } else {
                if (multimode > 1)
                    otherp = findotherplayer(s->yvel, &otherx);
                else {
                    otherp = s->yvel;
                    otherx = 0;
                }

                execute(i, s->yvel, otherx);

                if (multimode > 1 && sprite[ps[otherp].i].extra > 0 && s->yrepeat > 32 &&
                    sprite[ps[otherp].i].yrepeat < 32 && otherx < 1400 && p->knee_incs == 0) {
                    p->knee_incs = 1;
                    p->weapon_pos = -1;
                    p->actorsqu = ps[otherp].i;
                }
                if (god) {
                    s->extra = max_player_health;
                    s->cstat = 257;
                    p->jetpack_amount = 1599;
                }

                if (s->extra > 0) {
                    hittype[i].owner = i;
                } else {
                    p->posx = s->x;
                    p->posy = s->y;
                    p->posz = s->z - (20ul << 8);

                    p->newowner = -1;

                    if (p->wackedbyactor >= 0 && sprite[p->wackedbyactor].statnum < MAXSTATUS) {
                        p->ang +=
                            getincangle(
                                p->ang,
                                getangle(sprite[p->wackedbyactor].x - (unsigned long)p->posx,
                                         sprite[p->wackedbyactor].y - (unsigned long)p->posy)) >>
                            1;
                        p->ang &= 2047;
                    }
                }
                s->ang = p->ang;
            }
        } else {
            if (p->holoduke_on == -1) {
                deletesprite(i);
                goto next_actor;
            }

            hittype[i].bposx = s->x;
            hittype[i].bposy = s->y;
            hittype[i].bposz = s->z;

            s->cstat = 0;

            if (s->xrepeat < 42) {
                s->xrepeat += 4;
                s->cstat |= 2;
            } else
                s->xrepeat = 42;
            if (s->yrepeat < 36)
                s->yrepeat += 4;
            else {
                s->yrepeat = 36;
                if (sector[s->sectnum].lotag != 2)
                    makeitfall(i);
                if (s->zvel == 0 && sector[s->sectnum].lotag == 1)
                    s->z += (32ul << 8);
            }

            if (s->extra < 8) {
                s->xvel = 128;
                s->ang = p->ang;
                s->extra++;
                ssp(i, 0x10001);
            } else {
                s->ang = 2047 - p->ang;
                setsprite(i, s->x, s->y, s->z);
            }
        }

        if (sector[s->sectnum].ceilingstat & 1)
            s->shade += (sector[s->sectnum].ceilingshade - s->shade) >> 1;
        else
            s->shade += (sector[s->sectnum].floorshade - s->shade) >> 1;

    next_actor:
        i = nexti;
    }
}

/* Map sound tags that index soundm and soundpr must name samples in the
 * 450-entry bank. Random ambient events also require a nonnegative hitag. */
void movefx(void)
{
    short i, j, nexti, p;
    long x, ht;
    spritetype *s;

    i = headspritestat[11];
    while (i >= 0) {
        s = &sprite[i];

        nexti = nextspritestat[i];

        switch (s->picnum) {
        case RESPAWN:
            if (sprite[i].extra == 66) {
                /* Keep the donor assignment. Watcom reuses j in the voice search. */
                j = spawn(i, sprite[i].hitag);
                deletesprite(i);
                goto next_actor;
            } else if (sprite[i].extra > (66 - 13))
                sprite[i].extra++;
            break;

        case MUSICANDSFX:
            ht = s->hitag;

            if (hittype[i].temp_data[1] != SoundToggle) {
                hittype[i].temp_data[1] = SoundToggle;
                hittype[i].temp_data[0] = 0;
            }

            if (s->lotag >= 1000 && s->lotag < 2000) {
                x = ldist(&sprite[ps[screenpeek].i], s);
                if (x < ht && hittype[i].temp_data[0] == 0) {
                    FX_SetReverb(s->lotag - 1000);
                    hittype[i].temp_data[0] = 1;
                }
                if (x >= ht && hittype[i].temp_data[0] == 1) {
                    FX_SetReverb(0);
                    FX_SetReverbDelay(0);
                    hittype[i].temp_data[0] = 0;
                }
            } else if (s->lotag < 999 && (unsigned)sector[s->sectnum].lotag < 9 && AmbienceToggle &&
                       sector[sprite[i].sectnum].floorz != sector[sprite[i].sectnum].ceilingz) {
                if (soundm[s->lotag] & 2) {
                    x = dist(&sprite[ps[screenpeek].i], s);
                    if (x < ht && hittype[i].temp_data[0] == 0 &&
                        FX_VoiceAvailable(soundpr[s->lotag] - 1)) {
                        if ((unsigned char)numenvsnds == NumVoices) {
                            j = headspritestat[11];
                            while (j >= 0) {
                                if (sprite[i].picnum == MUSICANDSFX && j != i &&
                                    sprite[j].lotag < 999 && hittype[j].temp_data[0] == 1 &&
                                    dist(&sprite[j], &sprite[ps[screenpeek].i]) > x) {
                                    stopenvsound(sprite[j].lotag, j);
                                    break;
                                }
                                j = nextspritestat[j];
                            }
                            if (j == -1)
                                goto next_actor;
                        }
                        play_sprite_sound(s->lotag, i);
                        hittype[i].temp_data[0] = 1;
                    }
                    if (x >= ht && hittype[i].temp_data[0] == 1) {
                        hittype[i].temp_data[0] = 0;
                        stopenvsound(s->lotag, i);
                    }
                }
                if (soundm[s->lotag] & 16) {
                    if (hittype[i].temp_data[4] > 0)
                        hittype[i].temp_data[4]--;
                    else
                        for (p = connecthead; p >= 0; p = connectpoint2[p])
                            if (p == myconnectindex && ps[p].cursectnum == s->sectnum) {
                                j = s->lotag + ((unsigned)global_random % (s->hitag + 1));
                                sound(j);
                                hittype[i].temp_data[4] = 26 * 40 + (global_random % (26 * 40));
                            }
                }
            }
            break;
        }
    next_actor:
        i = nexti;
    }
}

extern long gravity;
extern long floorspace(short), ceilingspace(short);

/* Status 12. Watcom shares the empty-list exit with movefx above.
 * Keep the original sector for the floor tests even when ssp crosses
 * into a new one. The space checks use the sprite's new sector. */
void movefallers(void)
{
    short i, nexti, sect, j;
    spritetype *s;
    /* Watcom reuses one slot for saved health, gravity and scrap count. */
    long value;

    i = headspritestat[12];
    while (i >= 0) {
        nexti = nextspritestat[i];
        s = &sprite[i];

        sect = s->sectnum;

        if (hittype[i].temp_data[0] == 0) {
            /* Only a lethal explosion releases the entire tagged group. */
            s->z -= (16ul << 8);
            hittype[i].temp_data[1] = s->ang;
            value = s->extra;
            j = ifhitbyweapon(i);
            if (j >= 0) {
                if (j == FIREEXT || j == RPG || j == RADIUSEXPLOSION || j == SEENINE ||
                    j == OOZFILTER) {
                    if (s->extra <= 0) {
                        hittype[i].temp_data[0] = 1;
                        j = headspritestat[12];
                        while (j >= 0) {
                            if (sprite[j].hitag == sprite[i].hitag) {
                                hittype[j].temp_data[0] = 1;
                                sprite[j].cstat &= ~64;
                                if (sprite[j].picnum == CEILINGSTEAM || sprite[j].picnum == STEAM)
                                    sprite[j].cstat |= 32768;
                            }
                            j = nextspritestat[j];
                        }
                    }
                } else {
                    hittype[i].extra = 0;
                    s->extra = value;
                }
            }
            s->ang = hittype[i].temp_data[1];
            s->z += (16ul << 8);
        } else if (hittype[i].temp_data[0] == 1) {
            /* The release delay counts down by three. Movement starts
             * on the next tick, after assigning the initial velocities. */
            if (s->lotag > 0) {
                s->lotag -= 3;
                if (s->lotag <= 0) {
                    s->xvel = (32ul + krand()) & 63;
                    s->zvel = -(1024 + (krand() & 1023));
                }
            } else {
                if (s->xvel > 0) {
                    s->xvel -= 8;
                    ssp(i, 0x10001);
                }

                if (floorspace(s->sectnum))
                    value = 0;
                else if (ceilingspace(s->sectnum))
                    value = gravity / 6;
                else
                    value = gravity;

                if (s->z < (long)(sector[sect].floorz - (1ul << 8))) {
                    s->zvel += (unsigned long)value;
                    if (s->zvel > 6144)
                        s->zvel = 6144;
                    s->z += (unsigned long)s->zvel;
                }
                if ((long)(sector[sect].floorz - (unsigned long)s->z) < (16 << 8)) {
                    j = 1 + (krand() & 7);
                    for (value = 0; value < j; value++)
                        RANDOM_SCRAP(s, i);
                    deletesprite(i);
                }
            }
        }

        i = nexti;
    }
}

/* Retail moveweapons reuses the return at the end of ms. Compile all
 * intervening entries in their original order for both releases. */
#include "stand.c"
#include "weapons.c"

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

/* EPB's sector, sprite and wall initialization, adapted from Duke's PREMAP.C. */
#include "actors.h"
#include "mapclear.h"

#define MAXCYCLERS 256
#define MAXANIMWALLS 512
#define MAXSPRITES 4096
#define MAXSTATUS 1024
#define SECTOREFFECTOR 1
#define CYCLER 7
#define GPSPEED 10
#define CLOUDYSKIES 79
#define CITY_SKY 88
#define TECHLIGHT2 120
#define TECHLIGHT4 122
#define ACCESSSWITCH 130
#define SLOTDOOR 132
#define LIGHTSWITCH 134
#define SPACEDOORSWITCH 136
#define SPACELIGHTSWITCH 138
#define FRANKENSTINESWITCH 140
#define DIPSWITCH 162
#define DIPSWITCH2 164
#define BIGFORCE 230
#define SCREENBREAK1 263
#define SCREENBREAK2 264
#define SCREENBREAK3 265
#define SCREENBREAK4 266
#define SCREENBREAK5 267
#define SCREENBREAK6 268
#define SCREENBREAK9 271
#define SCREENBREAK10 272
#define SCREENBREAK11 273
#define SCREENBREAK12 274
#define SCREENBREAK13 275
#define SCREENBREAK14 4120
#define SCREENBREAK15 4123
#define SCREENBREAK16 4127
#define SCREENBREAK17 4128
#define SCREENBREAK18 4129
#define SCREENBREAK19 4125
#define W_TECHWALL1 293
#define W_TECHWALL2 297
#define W_TECHWALL3 301
#define W_TECHWALL4 305
#define WATERTILE2 336
#define FANSPRITE 407
#define FANSHADOW 412
#define MIRROR 560
#define W_FORCEFIELD 663
#define LIGHTSWITCH2 712
#define POWERSWITCH1 860
#define LOCKSWITCH1 862
#define POWERSWITCH2 864
#define HANDSWITCH 1111
#define PULLSWITCH 1122
#define FEMPIC1 1280
#define FEMPIC2 1289
#define BLANKSCREEN 1293
#define FEMPIC3 1298

#pragma pack(push, 1)
struct AnimatedWall {
    short wallnum;
    long tag;
};
#pragma pack(pop)
typedef char animwall_size[sizeof(struct AnimatedWall) == 6 ? 1 : -1];

extern struct AnimatedWall animwall[];
extern unsigned char show2dsector[128], show2dwall[1024], show2dsprite[512];
extern short numsectors, numwalls, numclouds, numcyclers, numanimwalls, mirrorcnt;
extern short clouds[], mirrorsector[], mirrorwall[], cyclers[][6];
extern long waloff[], lockout;
extern char too_many_cyclers[], too_many_switches[], too_many_mirrors[], too_many_walls[];
extern void resetprestat(short, char);
extern void tloadtile(short);
extern void setupbackdrop(short);
extern void gameexit(char *);

void prelevel(char g)
{
    short i, nexti, j, startwall, endwall, lotaglist;
    short lotags[65];

    clearbufbyte(show2dsector, sizeof(show2dsector), 0L);
    clearbufbyte(show2dwall, sizeof(show2dwall), 0L);
    clearbufbyte(show2dsprite, sizeof(show2dsprite), 0L);

    resetprestat(0, g);
    numclouds = 0;

    /* A tagged door skips the remaining sky and exit checks. */
    for (i = 0; i < numsectors; i++) {
        sector[i].extra = 256;

        switch (sector[i].lotag) {
        case 20:
        case 22:
            if (sector[i].floorz > sector[i].ceilingz)
                sector[i].lotag |= 32768;
            continue;
        }

        if (sector[i].ceilingstat & 1) {
            if (waloff[sector[i].ceilingpicnum] == 0) {
                if (sector[i].ceilingpicnum == CITY_SKY)
                    for (j = 0; j < 5; j++)
                        if (waloff[sector[i].ceilingpicnum + j] == 0)
                            tloadtile(sector[i].ceilingpicnum + j);
            }
            setupbackdrop(sector[i].ceilingpicnum);

            if (sector[i].ceilingpicnum == CLOUDYSKIES && numclouds < 127)
                clouds[numclouds++] = i;

            if (ps[0].one_parallax_sectnum == -1)
                ps[0].one_parallax_sectnum = i;
        }

        if (sector[i].lotag == 32767) {
            ps[0].max_secret_rooms++;
            continue;
        }

        if (sector[i].lotag == -1) {
            ps[0].exitx = wall[sector[i].wallptr].x;
            ps[0].exity = wall[sector[i].wallptr].y;
            continue;
        }
    }

    i = headspritestat[0];
    while (i >= 0) {
        /* Either marker can be deleted from the current list. */
        nexti = nextspritestat[i];

        if (sprite[i].lotag == -1 && (sprite[i].cstat & 16)) {
            ps[0].exitx = sprite[i].x;
            ps[0].exity = sprite[i].y;
        } else {
            switch (sprite[i].picnum) {
            case GPSPEED:
                sector[sprite[i].sectnum].extra = sprite[i].lotag;
                deletesprite(i);
                break;

            case CYCLER:
                if (numcyclers >= MAXCYCLERS)
                    gameexit(too_many_cyclers);
                cyclers[numcyclers][0] = sprite[i].sectnum;
                cyclers[numcyclers][1] = sprite[i].lotag;
                cyclers[numcyclers][2] = sprite[i].shade;
                cyclers[numcyclers][3] = sector[sprite[i].sectnum].floorshade;
                cyclers[numcyclers][4] = sprite[i].hitag;
                cyclers[numcyclers][5] = (sprite[i].ang == 1536);
                numcyclers++;
                deletesprite(i);
                break;
            }
        }
        i = nexti;
    }

    /* Effectors with tag 14 need the other sprites already in place. */
    for (i = 0; i < MAXSPRITES; i++) {
        if (sprite[i].statnum < MAXSTATUS) {
            if (sprite[i].picnum == SECTOREFFECTOR && sprite[i].lotag == 14)
                continue;
            spawn(-1, i);
        }
    }

    for (i = 0; i < MAXSPRITES; i++)
        if (sprite[i].statnum < MAXSTATUS) {
            if (sprite[i].picnum == SECTOREFFECTOR && sprite[i].lotag == 14)
                spawn(-1, i);
        }

    /* Apply each active switch tag to matching effectors just once. */
    lotaglist = 0;

    i = headspritestat[0];
    while (i >= 0) {
        switch (sprite[i].picnum) {
        case DIPSWITCH:
        case DIPSWITCH2:
        case ACCESSSWITCH:
        case PULLSWITCH:
        case HANDSWITCH:
        case SLOTDOOR:
        case LIGHTSWITCH:
        case SPACELIGHTSWITCH:
        case SPACEDOORSWITCH:
        case FRANKENSTINESWITCH:
        case LIGHTSWITCH2:
        case POWERSWITCH1:
        case LOCKSWITCH1:
        case POWERSWITCH2:
            break;
        case DIPSWITCH + 1:
        case DIPSWITCH2 + 1:
        case PULLSWITCH + 1:
        case HANDSWITCH + 1:
        case SLOTDOOR + 1:
        case LIGHTSWITCH + 1:
        case SPACELIGHTSWITCH + 1:
        case SPACEDOORSWITCH + 1:
        case FRANKENSTINESWITCH + 1:
        case LIGHTSWITCH2 + 1:
        case POWERSWITCH1 + 1:
        case LOCKSWITCH1 + 1:
        case POWERSWITCH2 + 1:
            for (j = 0; j < lotaglist; j++)
                if (sprite[i].lotag == lotags[j])
                    break;

            if (j == lotaglist) {
                lotags[lotaglist] = sprite[i].lotag;
                lotaglist++;
                if (lotaglist > 64)
                    gameexit(too_many_switches);

                j = headspritestat[3];
                while (j >= 0) {
                    if (sprite[j].lotag == 12 && sprite[j].hitag == sprite[i].lotag)
                        hittype[j].temp_data[0] = 1;
                    j = nextspritestat[j];
                }
            }
            break;
        }
        i = nextspritestat[i];
    }

    mirrorcnt = 0;

    for (i = 0; i < numwalls; i++) {
        walltype *wal;
        wal = &wall[i];

        if (wal->overpicnum == MIRROR && (wal->cstat & 32) != 0) {
            j = wal->nextsector;

            if (mirrorcnt > 63)
                gameexit(too_many_mirrors);
            if ((j >= 0) && sector[j].ceilingpicnum != MIRROR) {
                sector[j].ceilingpicnum = MIRROR;
                sector[j].floorpicnum = MIRROR;
                mirrorwall[mirrorcnt] = i;
                mirrorsector[mirrorcnt] = j;
                mirrorcnt++;
                continue;
            }
        }

        if (numanimwalls >= MAXANIMWALLS)
            gameexit(too_many_walls);

        animwall[numanimwalls].tag = 0;
        animwall[numanimwalls].wallnum = 0;

        switch (wal->overpicnum) {
        case FANSHADOW:
        case FANSPRITE:
            /* Both releases set these flags on the first wall. */
            wall[0].cstat |= 65;
            animwall[numanimwalls].wallnum = i;
            numanimwalls++;
            break;

        case W_FORCEFIELD:
            if (waloff[W_FORCEFIELD] == 0)
                for (j = 0; j < 3; j++)
                    tloadtile(W_FORCEFIELD + j);
            /* fall through */
        case W_FORCEFIELD + 1:
        case W_FORCEFIELD + 2:
            if (wal->shade > 31)
                wal->cstat = 0;
            else
                wal->cstat |= 85 + 256;

            if (wal->lotag && wal->nextwall >= 0)
                wall[wal->nextwall].lotag = wal->lotag;

            /* fall through */
        case BIGFORCE:
            animwall[numanimwalls].wallnum = i;
            numanimwalls++;

            continue;
        }

        wal->extra = -1;

        switch (wal->picnum) {
        case WATERTILE2:
            for (j = 0; j < 3; j++)
                if (waloff[wal->picnum + j] == 0)
                    tloadtile(wal->picnum + j);
            break;

        /* The tech and broken-screen groups do nothing in EPB. */
        case TECHLIGHT2:
        case TECHLIGHT4:
        case W_TECHWALL1:
        case W_TECHWALL2:
        case W_TECHWALL3:
        case W_TECHWALL4:
            break;
        case FEMPIC1:
        case FEMPIC2:
        case FEMPIC3:
            wal->extra = wal->picnum;
            animwall[numanimwalls].tag = -1;
            if (lockout) {
                if (wal->picnum == FEMPIC1)
                    wal->picnum = BLANKSCREEN;
                else
                    wal->picnum = SCREENBREAK6;
            }

            animwall[numanimwalls].wallnum = i;
            animwall[numanimwalls].tag = wal->picnum;
            numanimwalls++;
            break;

        case SCREENBREAK1:
        case SCREENBREAK2:
        case SCREENBREAK3:
        case SCREENBREAK4:
        case SCREENBREAK5:
        case SCREENBREAK9:
        case SCREENBREAK10:
        case SCREENBREAK11:
        case SCREENBREAK12:
        case SCREENBREAK13:
        case SCREENBREAK14:
        case SCREENBREAK15:
        case SCREENBREAK16:
        case SCREENBREAK17:
        case SCREENBREAK18:
        case SCREENBREAK19:
            break;
        }
    }

    /* Hide the original textures behind each mirror. */
    for (i = 0; i < mirrorcnt; i++) {
        startwall = sector[mirrorsector[i]].wallptr;
        endwall = startwall + sector[mirrorsector[i]].wallnum;
        for (j = startwall; j < endwall; j++) {
            wall[j].picnum = MIRROR;
            wall[j].overpicnum = MIRROR;
        }
    }
}

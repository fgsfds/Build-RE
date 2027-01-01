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

/* Adapted from Duke's PREMAP.C. EPB still precaches many of
 * Duke's tile ranges alongside its own player and font tiles. */
#include "roomview.h"
#include "actscale.h"
#include "mapclear.h"

extern short numwalls, numsectors, headspritesect[], nextspritesect[], connecthead, connectpoint2[],
    tilesizx[], tilesizy[];
extern long waloff[], monsters_off, multimode, level_number, volume_number, coop, xdim, ydim;
extern unsigned char gotpic[768];
extern unsigned char display_mirror, text_changed, status_changed, loadfromgrouponly;
extern char sounds[][14];
extern long SoundToggle, FXDevice, soundsiz[];
extern short badguy(spritetype *);
extern long kopen4load(char *, char), kread(long, void *, long), kfilelength(long);
extern void kclose(long);
extern void allocache(long *, long, unsigned char *);
extern void getpackets(void), loadtile(short);
extern void setviewtotile(short, long, long), setviewback(void), squarerotatetile(short);
extern void flushperms(void), setview(long, long, long, long);

#define MAXTILES 6144
#define NUMPAGES 1
#define NumSoundCards 13
#define PLAYER_TILES 523
#define max(a, b) ((a) > (b) ? (a) : (b))

#define LA 88
#define ATOMICHEALTH 100
#define VIEWSCREEN 502
#define APLAYER 532
#define FOOTPRINTS 550
#define TOILET 569
#define STALL 571
#define STALLBROKE 573
#define TOILETBROKE 615
#define CAMERA1 621
#define TOILETWATER 921
#define BROKEFIREHYDRENT 950
#define BULLETHOLE 952
#define HYDRENT 981
#define STARTALPHANUM 1025
#define ENDALPHANUM 1118
#define FEMPIC1 1280
#define SHARK 1550
#define LIZTROOP 1680
#define LIZTROOPRUNNING 1681
#define LIZTROOPSHOOT 1715
#define LIZTROOPJETPACK 1725
#define LIZTROOPONTOILET 1741
#define LIZTROOPDUCKING 1744
#define HEADJIB1 1768
#define LEGJIB1 1776
#define OCTABRAIN 1820
#define OCTABRAINSTAYPUT 1821
#define DRONE 1880
#define COMMANDER 1920
#define COMMANDERSTAYPUT 1921
#define RECON 1960
#define PIGCOP 2000
#define PIGCOPDIVE 2045
#define LIZMAN 2120
#define LIZMANSPITTING 2150
#define LIZMANFEEDING 2160
#define LIZMANJUMP 2165
#define LIZMANHEAD1 2201
#define LIZMANLEG1 2209
#define JIBS1 2245
#define JIBS5 2265
#define BURNING 2270
#define BURNING2 2310
#define CRACKKNUCKLES 2324
#define SMALLSMOKE 2329
#define SCRAP1 2400
#define BOTTOMSTATUSBAR 2462
#define FRAGBAR 2465
#define FIRSTGUN 2524
#define FIRSTGUNRELOAD 2528
#define BOSS1 2630
#define BOSS2 2710
#define BOSS3 2760
#define BIGALPHANUM 2940
#define MINIFONT 3072
#define NEWBEAST 4610
#define NEWBEASTSTAYPUT 4611

void tloadtile(short tilenume)
{
    gotpic[tilenume >> 3] |= (1 << (tilenume & 7));
}

void cachespritenum(short i)
{
    char maxc;
    short j;

    if (monsters_off && badguy(&sprite[i]))
        return;

    maxc = 1;
    switch (sprite[i].picnum) {
    case HYDRENT:
        tloadtile(BROKEFIREHYDRENT);
        for (j = TOILETWATER; j < (TOILETWATER + 4); j++)
            if (waloff[j] == 0)
                tloadtile(j);
        break;
    case TOILET:
        tloadtile(TOILETBROKE);
        for (j = TOILETWATER; j < (TOILETWATER + 4); j++)
            if (waloff[j] == 0)
                tloadtile(j);
        break;
    case STALL:
        tloadtile(STALLBROKE);
        for (j = TOILETWATER; j < (TOILETWATER + 4); j++)
            if (waloff[j] == 0)
                tloadtile(j);
        break;
    case RUBBERCAN:
        maxc = 2;
        break;
    case TOILETWATER:
        maxc = 4;
        break;
    case FEMPIC1:
        maxc = 44;
        break;
    case LIZTROOP:
    case LIZTROOPRUNNING:
    case LIZTROOPSHOOT:
    case LIZTROOPJETPACK:
    case LIZTROOPONTOILET:
    case LIZTROOPDUCKING:
        for (j = LIZTROOP; j < (LIZTROOP + 72); j++)
            if (waloff[j] == 0)
                tloadtile(j);
        for (j = HEADJIB1; j < LEGJIB1 + 3; j++)
            if (waloff[j] == 0)
                tloadtile(j);
        maxc = 0;
        break;
    case WOODENHORSE:
        maxc = 5;
        for (j = HORSEONSIDE; j < (HORSEONSIDE + 4); j++)
            if (waloff[j] == 0)
                tloadtile(j);
        break;
    case NEWBEAST:
    case NEWBEASTSTAYPUT:
        maxc = 90;
        break;
    case BOSS1:
    case BOSS2:
    case BOSS3:
        maxc = 30;
        break;
    case OCTABRAIN:
    case OCTABRAINSTAYPUT:
    case COMMANDER:
    case COMMANDERSTAYPUT:
        maxc = 38;
        break;
    case RECON:
        maxc = 13;
        break;
    case PIGCOP:
    case PIGCOPDIVE:
        maxc = 61;
        break;
    case SHARK:
        maxc = 30;
        break;
    case LIZMAN:
    case LIZMANSPITTING:
    case LIZMANFEEDING:
    case LIZMANJUMP:
        for (j = LIZMANHEAD1; j < LIZMANLEG1 + 3; j++)
            if (waloff[j] == 0)
                tloadtile(j);
        maxc = 80;
        break;
    case APLAYER:
        maxc = 0;
        if (multimode > 1) {
            maxc = 5;
            for (j = PLAYER_TILES; j < PLAYER_TILES + 106; j++)
                if (waloff[j] == 0)
                    tloadtile(j);
        }
        break;
    case ATOMICHEALTH:
        maxc = 14;
        break;
    case DRONE:
        maxc = 10;
        break;
    case EXPLODINGBARREL:
    case SEENINE:
    case OOZFILTER:
        maxc = 3;
        break;
    case NUKEBARREL:
    case CAMERA1:
        maxc = 5;
        break;
    }

    for (j = sprite[i].picnum; j < (sprite[i].picnum + maxc); j++)
        if (waloff[j] == 0)
            tloadtile(j);
}

void cachegoodsprites(void)
{
    short i;

    if (screen_size >= 8) {
        if (waloff[BOTTOMSTATUSBAR] == 0)
            tloadtile(BOTTOMSTATUSBAR);
        if (multimode > 1) {
            if (waloff[FRAGBAR] == 0)
                tloadtile(FRAGBAR);
            for (i = MINIFONT; i < MINIFONT + 63; i++)
                if (waloff[i] == 0)
                    tloadtile(i);
        }
    }

    tloadtile(VIEWSCREEN);
    for (i = STARTALPHANUM; i < ENDALPHANUM + 1; i++)
        if (waloff[i] == 0)
            tloadtile(i);
    for (i = FOOTPRINTS; i < FOOTPRINTS + 3; i++)
        if (waloff[i] == 0)
            tloadtile(i);
    for (i = BIGALPHANUM; i < BIGALPHANUM + 82; i++)
        if (waloff[i] == 0)
            tloadtile(i);
    for (i = BURNING; i < BURNING + 14; i++)
        if (waloff[i] == 0)
            tloadtile(i);
    for (i = BURNING2; i < BURNING2 + 14; i++)
        if (waloff[i] == 0)
            tloadtile(i);
    for (i = CRACKKNUCKLES; i < CRACKKNUCKLES + 4; i++)
        if (waloff[i] == 0)
            tloadtile(i);
    for (i = FIRSTGUN; i < FIRSTGUN + 3; i++)
        if (waloff[i] == 0)
            tloadtile(i);
    for (i = EXPLOSION2; i < EXPLOSION2 + 21; i++)
        if (waloff[i] == 0)
            tloadtile(i);
    tloadtile(BULLETHOLE);
    for (i = FIRSTGUNRELOAD; i < FIRSTGUNRELOAD + 8; i++)
        if (waloff[i] == 0)
            tloadtile(i);
    tloadtile(FOOTPRINTS);
    for (i = JIBS1; i < (JIBS5 + 5); i++)
        if (waloff[i] == 0)
            tloadtile(i);
    for (i = SCRAP1; i < (SCRAP1 + 19); i++)
        if (waloff[i] == 0)
            tloadtile(i);
    for (i = SMALLSMOKE; i < (SMALLSMOKE + 4); i++)
        if (waloff[i] == 0)
            tloadtile(i);
}

char getsound(unsigned short num)
{
    short fp;
    long l;

    if (num >= NUM_SOUNDS || SoundToggle == 0)
        return 0;
    if (FXDevice == NumSoundCards)
        return 0;

    fp = kopen4load(sounds[num], loadfromgrouponly);
    if (fp == -1)
        return 0;

    l = kfilelength(fp);
    soundsiz[num] = l;
    /* The first level also keeps five sounds above the usual size limit. */
    if ((level_number == 0 && volume_number == 0 &&
         (num == 189 || num == 232 || num == 99 || num == 233 || num == 17)) ||
        (l < 12288)) {
        sample_state[num].lock = 199;
        allocache((long *)&sample_state[num].data, l, &sample_state[num].lock);
        if (sample_state[num].data != 0)
            kread(fp, sample_state[num].data, l);
    }
    kclose(fp);
    return 1;
}

void precachenecessarysounds(void)
{
    short i, j;

    if (FXDevice == NumSoundCards)
        return;

    j = 0;
    for (i = 0; i < NUM_SOUNDS; i++)
        if (sample_state[i].data == 0) {
            j++;
            if ((j & 7) == 0)
                getpackets();
            getsound(i);
        }
}

void cacheit(void)
{
    short i, j;

    precachenecessarysounds();
    cachegoodsprites();

    /* The wall test is repeated. If the base tile was already
     * loaded, EPB skips the overpic as well. */
    for (i = 0; i < numwalls; i++)
        if (waloff[wall[i].picnum] == 0) {
            if (waloff[wall[i].picnum] == 0)
                tloadtile(wall[i].picnum);
            if (wall[i].overpicnum >= 0 && waloff[wall[i].overpicnum] == 0)
                tloadtile(wall[i].overpicnum);
        }

    for (i = 0; i < numsectors; i++) {
        if (waloff[sector[i].floorpicnum] == 0)
            tloadtile(sector[i].floorpicnum);
        if (waloff[sector[i].ceilingpicnum] == 0) {
            tloadtile(sector[i].ceilingpicnum);
            /* The original compares the cache address here. */
            if (waloff[sector[i].ceilingpicnum] == LA) {
                tloadtile(LA + 1);
                tloadtile(LA + 2);
            }
        }

        j = headspritesect[i];
        while (j >= 0) {
            if (sprite[j].xrepeat != 0 && sprite[j].yrepeat != 0 && (sprite[j].cstat & 32768) == 0)
                if (waloff[sprite[j].picnum] == 0)
                    cachespritenum(j);
            j = nextspritesect[j];
        }
    }

    j = 0;
    for (i = 0; i < MAXTILES; i++)
        if ((gotpic[i >> 3] & (1 << (i & 7))) && waloff[i] == 0) {
            loadtile((short)i);
            j++;
            if ((j & 7) == 0)
                getpackets();
        }
    clearbufbyte(gotpic, sizeof(gotpic), 0L);
}

void xyzmirror(short i, short wn)
{
    if (waloff[wn] == 0)
        loadtile(wn);
    setviewtotile(wn, tilesizy[wn], tilesizx[wn]);
    drawrooms(sprite[i].x, sprite[i].y, sprite[i].z, sprite[i].ang, 100 + sprite[i].shade,
              sprite[i].sectnum);
    display_mirror = 1;
    animatesprites(sprite[i].x, sprite[i].y, sprite[i].ang, 65536L);
    display_mirror = 0;
    drawmasks();
    setviewback();
    squarerotatetile(wn);
}

void vscrn(void)
{
    long i, j, ss, x1, x2, y1, y2;

    if (screen_size < 0)
        screen_size = 0;
    else if (screen_size > 63)
        screen_size = 64;
    if (screen_size == 0)
        flushperms();

    ss = max(screen_size - 8, 0);
    x1 = scale(ss, xdim, 160);
    x2 = xdim - x1;
    y1 = ss;
    y2 = 200;

    if (screen_size > 0 && coop != 1 && multimode > 1) {
        j = 0;
        for (i = connecthead; i >= 0; i = connectpoint2[i])
            if (i > j)
                j = i;
        if (j >= 1)
            y1 += 8;
        if (j >= 4)
            y1 += 8;
        if (j >= 8)
            y1 += 8;
        if (j >= 12)
            y1 += 8;
    }

    if (screen_size >= 8)
        y2 -= (ss + 34);

    y1 = scale(y1, ydim, 200);
    y2 = scale(y2, ydim, 200);
    setview(x1, y1, x2 - 1, y2 - 1);
    text_changed = NUMPAGES;
    status_changed = NUMPAGES;
}

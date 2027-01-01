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

/* Save and restore the Build world, script and player state.
 * Adapted from MENUES.C for EPB's version 117 records. */
#include "actors.h"
#include "starts.h"
#include "wallanim.h"
#include "mapclear.h"

#define BYTEVERSION 117
#define MAXSCRIPTSIZE 20460
#define MAXPLAYERS 16
#define MAXTILES 6144
#define MAXWALLS 8192
#define MAXSECTORS 1024
#define MAXSPRITES 4096
#define MAXSTATUS 1024
#define MAXCYCLERS 256
#define MAXANIMATES 64
#define MAXPSKYTILES 256
#define NUMPAGES 1
#define MODE_GAME 4
#define DUKE_JETPACK_IDLE 50
#define SCREENBREAK6 268
#define FEMPIC1 1280
#define FEMPIC2 1289
#define FEMPIC3 1298
#define BLANKSCREEN 1293

typedef struct File FILE;
extern FILE *fopen(const char *, const char *);
extern int fclose(FILE *);
extern long kopen4load(char *, char);
extern void kclose(long);
extern void kdfread(void *, unsigned, unsigned, long);
extern void dfwrite(void *, unsigned, unsigned, FILE *);
extern void allocache(long *, long, unsigned char *);
extern char *strcpy(char *, const char *);
extern char save_name[], net_save_name[], write_binary[], loading_save[], saved_quote[],
    fta_quotes[][64];

extern signed char multiflag, multiwhat, multipos, multiwho;
extern long multimode;
extern short myconnectindex, numplayers, screenpeek;
extern unsigned char ready2send, text_changed, status_changed;
extern long ototalclock;
extern volatile long totalclock;
extern char buf[], savegame[][22];
extern long volume_number, level_number, player_skill, m_level_number, m_volume_number,
    m_player_skill;
extern unsigned char walock[];
extern long waloff[];
extern short tilesizx[], tilesizy[];
extern short numwalls, numsectors, prevspritesect[], nextspritesect[], headspritesect[],
    prevspritestat[];
extern short numcyclers, cyclers[][6], spriteqloc, spriteqamount, spriteq[];
extern struct Player ps[MAXPLAYERS];
extern struct Start po[MAXPLAYERS];
extern struct AnimatedWall animwall[512];
extern long msx[2048], msy[2048];
extern short mirrorcnt, mirrorwall[], mirrorsector[];
extern unsigned char show2dsector[], actortype[];
extern char boardfilename[128];
extern short numclouds, clouds[], cloudx[], cloudy[];
extern long script[MAXSCRIPTSIZE], *actorscrptr[];
extern long lockclock, animatecnt, *animateptr[], animategoal[], animatevel[];
extern short pskybits, pskyoff[], animatesect[];
extern unsigned char earthquaketime, god, eog;
extern short from_bonus, secretlevel, last_level;
extern long respawn_monsters, m_respawn_monsters, respawn_items, m_respawn_items;
extern long respawn_inventory, m_respawn_inventory, monsters_off, m_monsters_off, coop, m_coop;
extern long auto_run, crosshair, marker, m_marker, ffire, m_ffire;
extern short camsprite, connecthead, connectpoint2[MAXPLAYERS], frags[MAXPLAYERS][MAXPLAYERS];
extern long randomseed, parallaxyscale, cameradist, cameraclock;
extern char gotpic[768];
/* The cache indexes 13-byte names across all episodes. */
extern char music_fn[][13];
extern unsigned char music_select, restorepalette, everyothertime, playerquitflag[];
extern long recstat, lockout, numinterpolations, startofdynamicinterpolations;
extern long *curipos[], bakipos[], show_shareware;

extern void FTA(short, struct Player *), vscrn(void), drawbackground(void), nextpage(void);
extern int menutext(int, int, short, short, char *);
extern void waitforeverybody(void), clearsoundlocks(void);
extern int FX_StopAllSounds(void), MUSIC_StopSong(void);
extern void cacheit(void), playmusic(char *), setpal(struct Player *), FX_SetReverb(int);
extern void setinterpolation(long *), setsectinterpolate(short);
extern void resetmys(void), flushpackets(void), clearfifo(void), resettimevars(void);

#define PN sprite[i].picnum
#define T2 hittype[i].temp_data[1]
#define T5 hittype[i].temp_data[4]
#define T6 hittype[i].temp_data[5]

int loadplayer(signed char spot)
{
    short k;
    char *fn = save_name;
    char *mpfn = net_save_name;
    char *fnptr;
    unsigned char scriptptrs[MAXSCRIPTSIZE];
    long fil, bv, i, j, x;
    long nump;

    /* Negative slots queue a synchronized action without opening a file. */
    if (spot < 0) {
        multiflag = 1;
        multiwhat = 0;
        multipos = -spot - 1;
        return -1;
    }

    if (multiflag == 2 && multiwho != myconnectindex) {
        fnptr = mpfn;
        mpfn[4] = spot + 'A';
        if (multimode > 9) {
            mpfn[6] = (multiwho / 10) + '0';
            mpfn[7] = (multiwho % 10) + '0';
        } else
            mpfn[7] = multiwho + '0';
    } else {
        fnptr = fn;
        fn[4] = spot + '0';
    }

    if ((fil = kopen4load(fnptr, 0)) == -1)
        return -1;

    ready2send = 0;
    kdfread(&bv, 4, 1, fil);
    if (bv != BYTEVERSION) {
        FTA(114, &ps[myconnectindex]);
        kclose(fil);
        ototalclock = totalclock;
        ready2send = 1;
        return 1;
    }
    kdfread(&nump, sizeof(nump), 1, fil);
    if (nump != numplayers) {
        kclose(fil);
        ototalclock = totalclock;
        ready2send = 1;
        FTA(124, &ps[myconnectindex]);
        return 1;
    }

    if (numplayers > 1) {
        text_changed = NUMPAGES;
        status_changed = NUMPAGES;
        vscrn();
        drawbackground();
        menutext(160, 100, 0, 0, loading_save);
        nextpage();
    }
    waitforeverybody();
    FX_StopAllSounds();
    clearsoundlocks();
    MUSIC_StopSong();

    if (numplayers > 1)
        kdfread(buf, 19, 1, fil);
    else
        kdfread(&savegame[spot][0], 19, 1, fil);
    kdfread(&volume_number, sizeof(volume_number), 1, fil);
    kdfread(&level_number, sizeof(level_number), 1, fil);
    kdfread(&player_skill, sizeof(player_skill), 1, fil);
    m_level_number = level_number;
    m_volume_number = volume_number;
    m_player_skill = player_skill;

    walock[MAXTILES - 3] = 1;
    if (waloff[MAXTILES - 3] == 0)
        allocache(&waloff[MAXTILES - 3], 160 * 100, &walock[MAXTILES - 3]);
    tilesizx[MAXTILES - 3] = 100;
    tilesizy[MAXTILES - 3] = 160;
    kdfread((char *)waloff[MAXTILES - 3], 160, 100, fil);

    kdfread(&numwalls, 2, 1, fil);
    kdfread(&wall[0], sizeof(walltype), MAXWALLS, fil);
    kdfread(&numsectors, 2, 1, fil);
    kdfread(&sector[0], sizeof(sectortype), MAXSECTORS, fil);
    kdfread(&sprite[0], sizeof(spritetype), MAXSPRITES, fil);
    kdfread(&headspritesect[0], 2, MAXSECTORS + 1, fil);
    kdfread(&prevspritesect[0], 2, MAXSPRITES, fil);
    kdfread(&nextspritesect[0], 2, MAXSPRITES, fil);
    kdfread(&headspritestat[0], 2, MAXSTATUS + 1, fil);
    kdfread(&prevspritestat[0], 2, MAXSPRITES, fil);
    kdfread(&nextspritestat[0], 2, MAXSPRITES, fil);
    kdfread(&numcyclers, sizeof(numcyclers), 1, fil);
    kdfread(&cyclers[0][0], 12, MAXCYCLERS, fil);
    kdfread(ps, sizeof(ps), 1, fil);
    kdfread(po, sizeof(po), 1, fil);
    kdfread(&numanimwalls, sizeof(numanimwalls), 1, fil);
    kdfread(&animwall, sizeof(animwall), 1, fil);
    kdfread(&msx[0], sizeof(long), sizeof(msx) / sizeof(long), fil);
    kdfread(&msy[0], sizeof(long), sizeof(msy) / sizeof(long), fil);
    kdfread(&spriteqloc, sizeof(short), 1, fil);
    kdfread(&spriteqamount, sizeof(short), 1, fil);
    kdfread(&spriteq[0], sizeof(short), spriteqamount, fil);
    kdfread(&mirrorcnt, sizeof(short), 1, fil);
    kdfread(&mirrorwall[0], sizeof(short), 64, fil);
    kdfread(&mirrorsector[0], sizeof(short), 64, fil);
    kdfread(&show2dsector[0], sizeof(char), MAXSECTORS >> 3, fil);
    kdfread(&actortype[0], sizeof(char), MAXTILES, fil);
    kdfread(&boardfilename[0], sizeof(boardfilename), 1, fil);
    kdfread(&numclouds, sizeof(numclouds), 1, fil);
    kdfread(&clouds[0], sizeof(short) << 7, 1, fil);
    kdfread(&cloudx[0], sizeof(short) << 7, 1, fil);
    kdfread(&cloudy[0], sizeof(short) << 7, 1, fil);

    /* The script bitmap marks byte offsets relative to script.
     * The second bitmap uses bits 0..2 for three actor temporaries. */
    kdfread(&scriptptrs[0], 1, MAXSCRIPTSIZE, fil);
    kdfread(&script[0], 4, MAXSCRIPTSIZE, fil);
    for (i = 0; i < MAXSCRIPTSIZE; i++)
        if (scriptptrs[i]) {
            j = (long)script[i] + (unsigned long)&script[0];
            script[i] = j;
        }
    kdfread(&actorscrptr[0], 4, MAXTILES, fil);
    for (i = 0; i < MAXTILES; i++)
        if (actorscrptr[i]) {
            j = (long)actorscrptr[i] + (unsigned long)&script[0];
            actorscrptr[i] = (long *)j;
        }
    kdfread(&scriptptrs[0], 1, MAXSPRITES, fil);
    kdfread(&hittype[0], sizeof(struct weaponhit), MAXSPRITES, fil);
    for (i = 0; i < MAXSPRITES; i++) {
        j = (long)(&script[0]);
        if (scriptptrs[i] & 1)
            T2 += (unsigned long)j;
        if (scriptptrs[i] & 2)
            T5 += (unsigned long)j;
        if (scriptptrs[i] & 4)
            T6 += (unsigned long)j;
    }

    kdfread(&lockclock, sizeof(lockclock), 1, fil);
    kdfread(&pskybits, sizeof(pskybits), 1, fil);
    kdfread(&pskyoff[0], sizeof(pskyoff[0]), MAXPSKYTILES, fil);
    kdfread(&animatecnt, sizeof(animatecnt), 1, fil);
    kdfread(&animatesect[0], 2, MAXANIMATES, fil);
    kdfread(&animateptr[0], 4, MAXANIMATES, fil);
    for (i = animatecnt - 1; i >= 0; i--)
        animateptr[i] = (long *)((long)animateptr[i] + (unsigned long)(&sector[0]));
    kdfread(&animategoal[0], 4, MAXANIMATES, fil);
    kdfread(&animatevel[0], 4, MAXANIMATES, fil);

    kdfread(&earthquaketime, sizeof(earthquaketime), 1, fil);
    kdfread(&from_bonus, sizeof(from_bonus), 1, fil);
    kdfread(&secretlevel, sizeof(secretlevel), 1, fil);
    kdfread(&respawn_monsters, sizeof(respawn_monsters), 1, fil);
    m_respawn_monsters = respawn_monsters;
    kdfread(&respawn_items, sizeof(respawn_items), 1, fil);
    m_respawn_items = respawn_items;
    kdfread(&respawn_inventory, sizeof(respawn_inventory), 1, fil);
    m_respawn_inventory = respawn_inventory;
    kdfread(&god, sizeof(god), 1, fil);
    kdfread(&auto_run, sizeof(auto_run), 1, fil);
    kdfread(&crosshair, sizeof(crosshair), 1, fil);
    kdfread(&monsters_off, sizeof(monsters_off), 1, fil);
    m_monsters_off = monsters_off;
    kdfread(&last_level, sizeof(last_level), 1, fil);
    kdfread(&eog, sizeof(eog), 1, fil);
    kdfread(&coop, sizeof(coop), 1, fil);
    m_coop = coop;
    kdfread(&marker, sizeof(marker), 1, fil);
    m_marker = marker;
    kdfread(&ffire, sizeof(ffire), 1, fil);
    m_ffire = ffire;
    kdfread(&camsprite, sizeof(camsprite), 1, fil);
    kdfread(&connecthead, sizeof(connecthead), 1, fil);
    kdfread(connectpoint2, sizeof(connectpoint2), 1, fil);
    kdfread(&numplayersprites, sizeof(numplayersprites), 1, fil);
    kdfread(frags, sizeof(frags), 1, fil);
    kdfread(&randomseed, sizeof(randomseed), 1, fil);
    kdfread(&global_random, sizeof(global_random), 1, fil);
    kdfread(&parallaxyscale, sizeof(parallaxyscale), 1, fil);
    kclose(fil);

    if (ps[myconnectindex].over_shoulder_on != 0) {
        cameradist = 0;
        cameraclock = 0;
        ps[myconnectindex].over_shoulder_on = 1;
    }
    screenpeek = myconnectindex;
    clearbufbyte(gotpic, sizeof(gotpic), 0L);
    clearsoundlocks();
    cacheit();
    music_select = (volume_number * 11ul) + level_number;
    playmusic(music_fn[music_select]);
    ps[myconnectindex].gm = MODE_GAME;
    recstat = 0;
    if (ps[myconnectindex].jetpack_on)
        play_sprite_sound(DUKE_JETPACK_IDLE, ps[myconnectindex].i);
    restorepalette = 1;
    setpal(&ps[myconnectindex]);
    vscrn();
    FX_SetReverb(0);

    if (lockout == 0) {
        for (x = 0; x < numanimwalls; x++)
            if (wall[animwall[x].wallnum].extra >= 0)
                wall[animwall[x].wallnum].picnum = wall[animwall[x].wallnum].extra;
    } else {
        for (x = 0; x < numanimwalls; x++)
            switch (wall[animwall[x].wallnum].picnum) {
            case FEMPIC1:
                wall[animwall[x].wallnum].picnum = BLANKSCREEN;
                break;
            case FEMPIC2:
            case FEMPIC3:
                wall[animwall[x].wallnum].picnum = SCREENBREAK6;
                break;
            }
    }

    numinterpolations = 0;
    startofdynamicinterpolations = 0;
    k = headspritestat[3];
    while (k >= 0) {
        switch (sprite[k].lotag) {
        case 31:
            setinterpolation(&sector[sprite[k].sectnum].floorz);
            break;
        case 32:
            setinterpolation(&sector[sprite[k].sectnum].ceilingz);
            break;
        case 25:
            setinterpolation(&sector[sprite[k].sectnum].floorz);
            setinterpolation(&sector[sprite[k].sectnum].ceilingz);
            break;
        case 17:
            setinterpolation(&sector[sprite[k].sectnum].floorz);
            setinterpolation(&sector[sprite[k].sectnum].ceilingz);
            break;
        case 0:
        case 5:
        case 6:
        case 11:
        case 14:
        case 15:
        case 16:
        case 26:
        case 30:
            setsectinterpolate(k);
            break;
        }
        k = nextspritestat[k];
    }
    for (i = numinterpolations - 1; i >= 0; i--)
        bakipos[i] = *curipos[i];
    for (i = animatecnt - 1; i >= 0; i--)
        setinterpolation(animateptr[i]);

    show_shareware = 0;
    everyothertime = 0;
    clearbufbyte(playerquitflag, MAXPLAYERS, 0x01010101);
    resetmys();
    ready2send = 1;
    flushpackets();
    clearfifo();
    waitforeverybody();
    resettimevars();
    return 0;
}

int saveplayer(signed char spot)
{
    long i, j;
    char *fn = save_name;
    char *mpfn = net_save_name;
    char *fnptr;
    unsigned char scriptptrs[MAXSCRIPTSIZE];
    FILE *fil;
    long bv = BYTEVERSION;

    /* Negative slots queue a synchronized action without opening a file. */
    if (spot < 0) {
        multiflag = 1;
        multiwhat = 1;
        multipos = -spot - 1;
        return -1;
    }
    waitforeverybody();

    if (multiflag == 2 && multiwho != myconnectindex) {
        fnptr = mpfn;
        mpfn[4] = spot + 'A';
        if (multimode > 9) {
            mpfn[6] = (multiwho / 10) + '0';
            /* The writer adds the full player number to '0'.
             * The reader takes the remainder instead. */
            mpfn[7] = multiwho + '0';
        } else
            mpfn[7] = multiwho + '0';
    } else {
        fnptr = fn;
        fn[4] = spot + '0';
    }

    if ((fil = fopen(fnptr, write_binary)) == 0)
        return -1;

    ready2send = 0;
    dfwrite(&bv, 4, 1, fil);
    dfwrite(&multimode, sizeof(multimode), 1, fil);
    dfwrite(&savegame[spot][0], 19, 1, fil);
    dfwrite(&volume_number, sizeof(volume_number), 1, fil);
    dfwrite(&level_number, sizeof(level_number), 1, fil);
    dfwrite(&player_skill, sizeof(player_skill), 1, fil);
    dfwrite((char *)waloff[MAXTILES - 1], 160, 100, fil);

    dfwrite(&numwalls, 2, 1, fil);
    dfwrite(&wall[0], sizeof(walltype), MAXWALLS, fil);
    dfwrite(&numsectors, 2, 1, fil);
    dfwrite(&sector[0], sizeof(sectortype), MAXSECTORS, fil);
    dfwrite(&sprite[0], sizeof(spritetype), MAXSPRITES, fil);
    dfwrite(&headspritesect[0], 2, MAXSECTORS + 1, fil);
    dfwrite(&prevspritesect[0], 2, MAXSPRITES, fil);
    dfwrite(&nextspritesect[0], 2, MAXSPRITES, fil);
    dfwrite(&headspritestat[0], 2, MAXSTATUS + 1, fil);
    dfwrite(&prevspritestat[0], 2, MAXSPRITES, fil);
    dfwrite(&nextspritestat[0], 2, MAXSPRITES, fil);
    dfwrite(&numcyclers, sizeof(numcyclers), 1, fil);
    dfwrite(&cyclers[0][0], 12, MAXCYCLERS, fil);
    dfwrite(ps, sizeof(ps), 1, fil);
    dfwrite(po, sizeof(po), 1, fil);
    dfwrite(&numanimwalls, sizeof(numanimwalls), 1, fil);
    dfwrite(&animwall, sizeof(animwall), 1, fil);
    dfwrite(&msx[0], sizeof(long), sizeof(msx) / sizeof(long), fil);
    dfwrite(&msy[0], sizeof(long), sizeof(msy) / sizeof(long), fil);
    dfwrite(&spriteqloc, sizeof(short), 1, fil);
    dfwrite(&spriteqamount, sizeof(short), 1, fil);
    dfwrite(&spriteq[0], sizeof(short), spriteqamount, fil);
    dfwrite(&mirrorcnt, sizeof(short), 1, fil);
    dfwrite(&mirrorwall[0], sizeof(short), 64, fil);
    dfwrite(&mirrorsector[0], sizeof(short), 64, fil);
    dfwrite(&show2dsector[0], sizeof(char), MAXSECTORS >> 3, fil);
    dfwrite(&actortype[0], sizeof(char), MAXTILES, fil);
    dfwrite(&boardfilename[0], sizeof(boardfilename), 1, fil);
    dfwrite(&numclouds, sizeof(numclouds), 1, fil);
    dfwrite(&clouds[0], sizeof(short) << 7, 1, fil);
    dfwrite(&cloudx[0], sizeof(short) << 7, 1, fil);
    dfwrite(&cloudy[0], sizeof(short) << 7, 1, fil);

    /* Restore each converted pointer after its block is written.
     * An actor entry of zero means there is no script for its tile. */
    for (i = 0; i < MAXSCRIPTSIZE; i++) {
        if ((long)script[i] >= (long)(&script[0]) &&
            (long)script[i] < (long)(&script[MAXSCRIPTSIZE])) {
            scriptptrs[i] = 1;
            j = (long)script[i] - (unsigned long)&script[0];
            script[i] = j;
        } else
            scriptptrs[i] = 0;
    }
    dfwrite(&scriptptrs[0], 1, MAXSCRIPTSIZE, fil);
    dfwrite(&script[0], 4, MAXSCRIPTSIZE, fil);
    for (i = 0; i < MAXSCRIPTSIZE; i++)
        if (scriptptrs[i]) {
            j = script[i] + (unsigned long)&script[0];
            script[i] = j;
        }
    for (i = 0; i < MAXTILES; i++)
        if (actorscrptr[i]) {
            j = (long)actorscrptr[i] - (unsigned long)&script[0];
            actorscrptr[i] = (long *)j;
        }
    dfwrite(&actorscrptr[0], 4, MAXTILES, fil);
    for (i = 0; i < MAXTILES; i++)
        if (actorscrptr[i]) {
            j = (long)actorscrptr[i] + (unsigned long)&script[0];
            actorscrptr[i] = (long *)j;
        }
    for (i = 0; i < MAXSPRITES; i++) {
        scriptptrs[i] = 0;
        if (actorscrptr[PN] == 0)
            continue;
        j = (long)&script[0];
        if (T2 >= j && T2 < (long)(&script[MAXSCRIPTSIZE])) {
            scriptptrs[i] |= 1;
            T2 -= j;
        }
        if (T5 >= j && T5 < (long)(&script[MAXSCRIPTSIZE])) {
            scriptptrs[i] |= 2;
            T5 -= j;
        }
        if (T6 >= j && T6 < (long)(&script[MAXSCRIPTSIZE])) {
            scriptptrs[i] |= 4;
            T6 -= j;
        }
    }
    dfwrite(&scriptptrs[0], 1, MAXSPRITES, fil);
    dfwrite(&hittype[0], sizeof(struct weaponhit), MAXSPRITES, fil);
    for (i = 0; i < MAXSPRITES; i++) {
        if (actorscrptr[PN] == 0)
            continue;
        j = (long)&script[0];
        if (scriptptrs[i] & 1)
            T2 += (unsigned long)j;
        if (scriptptrs[i] & 2)
            T5 += (unsigned long)j;
        if (scriptptrs[i] & 4)
            T6 += (unsigned long)j;
    }

    dfwrite(&lockclock, sizeof(lockclock), 1, fil);
    dfwrite(&pskybits, sizeof(pskybits), 1, fil);
    dfwrite(&pskyoff[0], sizeof(pskyoff[0]), MAXPSKYTILES, fil);
    dfwrite(&animatecnt, sizeof(animatecnt), 1, fil);
    dfwrite(&animatesect[0], 2, MAXANIMATES, fil);
    for (i = animatecnt - 1; i >= 0; i--)
        animateptr[i] = (long *)((long)animateptr[i] - (unsigned long)(&sector[0]));
    dfwrite(&animateptr[0], 4, MAXANIMATES, fil);
    for (i = animatecnt - 1; i >= 0; i--)
        animateptr[i] = (long *)((long)animateptr[i] + (unsigned long)(&sector[0]));
    dfwrite(&animategoal[0], 4, MAXANIMATES, fil);
    dfwrite(&animatevel[0], 4, MAXANIMATES, fil);

    dfwrite(&earthquaketime, sizeof(earthquaketime), 1, fil);
    dfwrite(&from_bonus, sizeof(from_bonus), 1, fil);
    dfwrite(&secretlevel, sizeof(secretlevel), 1, fil);
    dfwrite(&respawn_monsters, sizeof(respawn_monsters), 1, fil);
    dfwrite(&respawn_items, sizeof(respawn_items), 1, fil);
    dfwrite(&respawn_inventory, sizeof(respawn_inventory), 1, fil);
    dfwrite(&god, sizeof(god), 1, fil);
    dfwrite(&auto_run, sizeof(auto_run), 1, fil);
    dfwrite(&crosshair, sizeof(crosshair), 1, fil);
    dfwrite(&monsters_off, sizeof(monsters_off), 1, fil);
    dfwrite(&last_level, sizeof(last_level), 1, fil);
    dfwrite(&eog, sizeof(eog), 1, fil);
    dfwrite(&coop, sizeof(coop), 1, fil);
    dfwrite(&marker, sizeof(marker), 1, fil);
    dfwrite(&ffire, sizeof(ffire), 1, fil);
    dfwrite(&camsprite, sizeof(camsprite), 1, fil);
    dfwrite(&connecthead, sizeof(connecthead), 1, fil);
    dfwrite(connectpoint2, sizeof(connectpoint2), 1, fil);
    dfwrite(&numplayersprites, sizeof(numplayersprites), 1, fil);
    dfwrite(frags, sizeof(frags), 1, fil);
    dfwrite(&randomseed, sizeof(randomseed), 1, fil);
    dfwrite(&global_random, sizeof(global_random), 1, fil);
    dfwrite(&parallaxyscale, sizeof(parallaxyscale), 1, fil);
    fclose(fil);

    if (multimode < 2) {
        strcpy(fta_quotes[122], saved_quote);
        FTA(122, &ps[myconnectindex]);
    }
    ready2send = 1;
    waitforeverybody();
    ototalclock = totalclock;
    return 0;
}

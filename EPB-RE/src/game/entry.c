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

/* EPB level entry, adapted from Duke's PREMAP.C. */
#include "actors.h"
#include "gameio.h"
#include "mapclear.h"
#include "mapcopy.h"

#define MAXPLAYERS 16
#define MOVEFIFOSIZ 256
#define MODE_DEMO 2
#define MODE_GAME 4
#define MODE_EOL 8
#define MODE_RESTART 32
#define LOADING_WHEEL 3813
#define LOADSCREEN 3281
#define FLOORSLIME 200
#define HURTRAIL 859
#define FLOORPLASMA 1082
#ifdef GAME_UPDATE
#define PISTOL_WEAPON 9
#else
#define PISTOL_WEAPON 6
#endif
#define KNEE_WEAPON 0

extern long recstat, screen_size, xdim, ydim;
extern volatile long totalclock;
extern short myconnectindex;
extern unsigned char palette[];
extern char loading_text[];
extern void palto(char, char, char, long), vscrn(void), clearview(long), nextpage(void);
extern void KB_FlushKeyboardQueue(void);
extern int menutext(int, int, short, short, char *);
extern void tag_line(int, int, int, int, const char *);
/* The update passes the full shifted clock in ECX. */
extern void rotatesprite(long, long, long, unsigned long, short, signed char, unsigned char, int,
                         long, long, long, long);
extern long syncvaltail, syncvaltottail, bufferjitter, mymaxlag, otherminlag;
extern long movefifoplc, movefifosendplc, fakemovefifoplc;
extern long avgfvel, avgsvel, avgavel, avghorz, avgbits;
extern char syncstat;
extern long myminlag[], movefifoend[], syncvalhead[];
extern struct Input loc, sync[MAXPLAYERS], inputfifo[MOVEFIFOSIZ][MAXPLAYERS];
extern long myx, omyx, myxvel, myy, omyy, myyvel, myz, omyz, myzvel;
extern short myang, omyang, myhoriz, omyhoriz, myhorizoff, omyhorizoff, mycursectnum,
    myjumpingcounter;
extern char myjumpingtoggle, myonground, myhardlanding, myreturntocenter;
extern long m_recstat, respawn_monsters, m_respawn_monsters, respawn_items, m_respawn_items;
extern long respawn_inventory, m_respawn_inventory, monsters_off, m_monsters_off, coop, m_coop;
extern long marker, m_marker, ffire, m_ffire, volume_number, level_number;
extern void FX_StopAllSounds(void), clearsoundlocks(void), FX_SetReverb(int);
extern char level_file_names[][128], *map_name, tempbuf[], map_error[], level_music[];
extern unsigned wrap_strlen(const char *);
extern int sprintf(char *, const char *, ...);
extern int getch(void);
extern int loadboard(char *, long *, long *, long *, short *, short *);
extern void gameexit(char *), prelevel(char), alignwarpelevators(void), resetpspritevars(char);
extern char gotpic[768], cachedebug, automapping;
extern void cacheit(void), playmusic(char *), opendemowrite(void);
extern short connecthead, connectpoint2[], last_level;
extern long numinterpolations;
extern void resetweapons(short), resetinventory(short), setpal(struct Player *), flushperms(void);
extern char everyothertime, restorepalette, playerquitflag[];
extern long *curipos[], bakipos[];
extern void flushpackets(void), waitforeverybody(void), drawbackground(void),
    displayrooms(short, long);
extern void clearfrags(void), resettimevars(void);

void dofrontscreens(void)
{
    long i, j;
#ifdef GAME_UPDATE
    long finish = totalclock + 400;
#else
    if (recstat != 2)
#endif
    {
        ps[myconnectindex].palette = palette;
        for (j = 0; j < 63; j += 7)
            palto(0, 0, 0, j);
        i = screen_size;
        screen_size = 0;
        vscrn();
        clearview(0L);
#ifdef GAME_UPDATE
        while (finish > totalclock) {
            vscrn();
            clearview(0L);
            rotatesprite(320 << 15, 200 << 15, 65536L, (unsigned long)totalclock << 4,
                         LOADING_WHEEL, 0, 0, 2 + 8, 0, 0, xdim - 1, ydim - 1);
            tag_line(280, 185, 0, 0, loading_text);
            nextpage();
            /* Each completed page moves the deadline out by one tick. */
            finish++;
        }
        vscrn();
        clearview(0L);
#endif
        nextpage();
        for (j = 63; j > 0; j -= 7)
            palto(0, 0, 0, j);
        KB_FlushKeyboardQueue();
        screen_size = i;
    }
#ifndef GAME_UPDATE
    else {
        clearview(0L);
        ps[myconnectindex].palette = palette;
        palto(0, 0, 0, 0);
        rotatesprite(320 << 15, 200 << 15, 65536L, 0, LOADSCREEN, 0, 0, 2 + 8 + 64, 0, 0, xdim - 1,
                     ydim - 1);
        menutext(160, 105, 0, 0, loading_text);
        nextpage();
    }
#endif
}

void clearfifo(void)
{
    syncvaltail = 0L;
    syncvaltottail = 0L;
    syncstat = 0;
    bufferjitter = 1;

    movefifoplc = movefifosendplc = fakemovefifoplc = 0;
    avgfvel = avgsvel = avgavel = avghorz = avgbits = 0;
    otherminlag = mymaxlag = 0;

    clearbufbyte(myminlag, MAXPLAYERS << 2, 0L);
    clearbufbyte(&loc, sizeof(struct Input), 0L);
    clearbufbyte(&sync[0], sizeof(sync), 0L);
    clearbufbyte(inputfifo, sizeof(struct Input) * MOVEFIFOSIZ * MAXPLAYERS, 0L);

    /* Both games clear myminlag again with the doubleword helper. */
    clearbuf(movefifoend, MAXPLAYERS, 0L);
    clearbuf(syncvalhead, MAXPLAYERS, 0L);
    clearbuf(myminlag, MAXPLAYERS, 0L);
}

void resetmys(void)
{
    /* Seed both frames of local prediction from the same player. */
    myx = omyx = ps[myconnectindex].posx;
    myy = omyy = ps[myconnectindex].posy;
    myz = omyz = ps[myconnectindex].posz;
    myxvel = myyvel = myzvel = 0;
    myang = omyang = ps[myconnectindex].ang;
    myhoriz = omyhoriz = ps[myconnectindex].horiz;
    myhorizoff = omyhorizoff = ps[myconnectindex].horizoff;
    mycursectnum = ps[myconnectindex].cursectnum;
    myjumpingcounter = ps[myconnectindex].jumping_counter;
    myjumpingtoggle = ps[myconnectindex].jumping_toggle;
    myonground = ps[myconnectindex].on_ground;
    myhardlanding = ps[myconnectindex].hard_landing;
    myreturntocenter = ps[myconnectindex].return_to_center;
}

void enterlevel(char g)
{
    short i;
    long length;
    char levname[256];

    if ((g & MODE_DEMO) != MODE_DEMO)
        recstat = m_recstat;
    respawn_monsters = m_respawn_monsters;
    respawn_items = m_respawn_items;
    respawn_inventory = m_respawn_inventory;
    monsters_off = m_monsters_off;
    coop = m_coop;
    marker = m_marker;
    ffire = m_ffire;

    if ((g & MODE_DEMO) == 0 && recstat == 2)
        recstat = 0;

    FX_StopAllSounds();
    clearsoundlocks();
    FX_SetReverb(0);

    i = screen_size;
    screen_size = 0;
    dofrontscreens();
    vscrn();
    screen_size = i;

    /* The historical code still prepares a marked name on the stack,
     * but the board loader receives the separate map pointer. */
    length = wrap_strlen(level_file_names[(volume_number * 11) + level_number]);
    copybufbyte(level_file_names[(volume_number * 11) + level_number], &levname[0], length);
    levname[length] = 255;
    levname[length + 1] = 0;

    if (loadboard(map_name, &ps[0].posx, &ps[0].posy, &ps[0].posz, &ps[0].ang, &ps[0].cursectnum) ==
        -1) {
        sprintf(tempbuf, map_error, level_file_names[(volume_number * 11) + level_number]);
#ifdef GAME_UPDATE
        getch();
#endif
        gameexit(tempbuf);
    }

    clearbufbyte(gotpic, sizeof(gotpic), 0L);

    prelevel(g);

    alignwarpelevators();
    resetpspritevars(g);

    cachedebug = 0;
    automapping = 0;

    cacheit();
    playmusic(level_music);

    if ((g & MODE_GAME) || (g & MODE_EOL))
        ps[myconnectindex].gm = MODE_GAME;
    else if (g & MODE_RESTART) {
        if (recstat == 2)
            ps[myconnectindex].gm = MODE_DEMO;
        else
            ps[myconnectindex].gm = MODE_GAME;
    }

    if ((recstat == 1) && (g & MODE_RESTART) != MODE_RESTART)
        opendemowrite();

    /* Hazardous floor starts strip the pistol after the regular reset. */
    for (i = connecthead; i >= 0; i = connectpoint2[i])
        switch (sector[sprite[ps[i].i].sectnum].floorpicnum) {
        case HURTRAIL:
        case FLOORSLIME:
        case FLOORPLASMA:
            resetweapons(i);
            resetinventory(i);
            ps[i].gotweapon[PISTOL_WEAPON] = 0;
            ps[i].ammo_amount[PISTOL_WEAPON] = 0;
            ps[i].curr_weapon = KNEE_WEAPON;
            ps[i].kickback_pic = 0;
            break;
        }

    resetmys();

    ps[myconnectindex].palette = palette;
    palto(0, 0, 0, 0);

    setpal(&ps[myconnectindex]);
    flushperms();

    everyothertime = 0;
    global_random = 0;

    last_level = level_number + 1;

    clearfifo();

    /* The first rendered frame has no earlier positions to interpolate. */
    for (i = numinterpolations - 1; i >= 0; i--)
        bakipos[i] = *curipos[i];

    restorepalette = 1;

    flushpackets();
    waitforeverybody();

    palto(0, 0, 0, 0);
    vscrn();
    clearview(0L);
    drawbackground();
    displayrooms(myconnectindex, 65536);

    clearbufbyte(playerquitflag, MAXPLAYERS, 0x01010101);
    ps[myconnectindex].over_shoulder_on = 0;

    clearfrags();

    resettimevars();
}

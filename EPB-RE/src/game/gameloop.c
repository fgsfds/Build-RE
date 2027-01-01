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

/* Demos, movement and order screens from Enhanced Duke GAME.C.
 * The engine supplies a complete demo header, whole multiplayer frames,
 * 1 to 16 connected players and valid sprite and sector indices for
 * prediction. Counters and coordinates use the original 32-bit wrap. */
#include "player.h"
#include "gameio.h"
#include "copybyte.h"
#include "actmul.h"
#include "actabs.h"
#include "actsign.h"
#include "world.h"

#define ORDERING 3270
#define MAXPLAYERS 16
#define MOVEFIFOSIZ 256
#define BYTEVERSION 117
#define RECSYNCBUFSIZ 2520
#define MODE_MENU 1
#define MODE_DEMO 2
#define MODE_GAME 4
#define MODE_EOL 8
#define MODE_TYPE 16
#define MODE_END 128
#define TICRATE 120
#define TICSPERFRAME 4
#define NUMPAGES 1
#define gamefunc_SendMessage 37
#define min(x, y) (((x) < (y)) ? (x) : (y))
#define max(x, y) (((x) > (y)) ? (x) : (y))
#define BUTTON(b) ((control_buttons[(b) >> 5] >> ((b) & 31)) & 1)
#define MAXSPRITES 4096
#define MAXSECTORS 1024
#define MIRROR 560
#define PHEIGHT (38 << 8)
#define CLIPMASK0 0x10001
#define KNEE_WEAPON 0
#ifdef GAME_UPDATE
#define TRIPBOMB_WEAPON 16
#else
#define TRIPBOMB_WEAPON 13
#endif
#define MAXUSERQUOTES 4
#define GENERIC_AMBIENCE17 177
#define ADD(a, b) ((long)((a) + (unsigned long)(b)))
#define DIFF(a, b) ((long)((a) - (unsigned long)(b)))

typedef struct Input input;
extern short connecthead, connectpoint2[], myconnectindex, numplayers;
extern long multimode, recstat, m_recstat, movefifoplc, fakemovefifoplc, movefifoend[];
extern input inputfifo[MOVEFIFOSIZ][MAXPLAYERS];
extern char domovethings(void);
extern long xdim, ydim;
extern void setview(long, long, long, long);
extern void rotatesprite(long, long, long, short, int, int, int, int, long, long, long, long);
extern void getpackets(void);

extern char demo_template[], demo_out[], firstdemofile[], demo_write[];
extern char player_names[MAXPLAYERS][32], boardfilename[128];
extern unsigned char loadfromgrouponly;
extern long volume_number, level_number, player_skill, m_coop, m_ffire, m_monsters_off;
extern long m_respawn_monsters, m_respawn_items, m_respawn_inventory, playerai, auto_run;
extern long m_level_number, m_volume_number;
extern unsigned char god, eog, showallmap, clipping, scrollmode, overhead_on, showweapons;
extern char cashman;
extern short pause_on;
extern long recfilep, reccnt;
extern unsigned long totalreccnt;
extern input recsync[RECSYNCBUFSIZ];
extern long kopen4load(char *, char), kread(long, void *, long);
/* The two counted reads also set ECX to 1 before calling the same
 * three-register entry. No stack argument is added. */
extern long kread_counted(long, void *, long, long);
#pragma aux kread_counted "kread_"
extern void kclose(long), newgame(char, char, char);
typedef struct File FILE;
extern FILE *frecfilep, *fopen(const char *, const char *);
extern unsigned fwrite(const void *, unsigned, unsigned, FILE *);
extern int fclose(FILE *), fseek(FILE *, long, int);
extern void dfwrite(void *, unsigned, unsigned, FILE *);
extern void kdfread(void *, unsigned, unsigned, long);

typedef struct {
    long dx, dy, dz, dyaw, dpitch, droll;
} ControlInfo;
extern unsigned long control_buttons[2];

extern char which_demo, in_menu;
extern unsigned char text_changed, status_changed, ready2send, palette[];
extern long lockclock, camera_time;
extern volatile long totalclock;
extern short screenpeek, last_camsprite, camerasprite, inputloc;
extern char typebuf[];
extern volatile unsigned char escape_pressed;
extern void palto(char, char, char, long), drawbackground(void), menus(void), nextpage(void);
extern void enterlevel(char), flushperms(void), clearsoundlocks(void), FX_StopAllSounds(void);
extern void displayrooms(short, long), displayrest(long), nonsharedkeys(void);
extern void intomenusounds(void), typemode(void), operatefta(void);
extern void CONTROL_GetInput(ControlInfo *), CONTROL_ClearButton(int);
extern void KB_FlushKeyboardQueue(void);
extern long KB_KeyWaiting(void);

extern long bufferjitter;
extern long myx, omyx, myxvel, myy, omyy, myyvel, myz, omyz, myzvel;
extern short myang, omyang, myhoriz, omyhoriz, myhorizoff, omyhorizoff, mycursectnum,
    myjumpingcounter;
extern char myjumpingtoggle, myonground, myhardlanding, myreturntocenter;
extern long myxbak[], myybak[], myzbak[], myhorizbak[];
extern short myangbak[];
extern void fakedomovethings(void);
extern short sintable[];
extern long running_speed, gc;
extern long floorspace(short), ceilingspace(short);
extern void getzrange(long, long, long, short, long *, long *, long *, long *, long, unsigned long);
extern long getflorzofslope(short, long, long), getceilzofslope(short, long, long);
extern void updatesector(long, long, short *);
extern short badguy(spritetype *);
extern int getangle(long, long), integer_abs(int);
extern int clipmove(long *, long *, long *, short *, long, long, long, long, long, unsigned long);
extern int pushmove(long *, long *, long *, short *, long, long, long, unsigned long);

/* Duke's DUKE3D.H returns its sign in the full register. The Build
 * helper used for quote positioning only adds the carry to AL. */
extern int sgn();
#pragma aux sgn = "add ebx, ebx" "sbb eax, eax" "cmp eax, ebx" "adc eax, 0" \
    parm nomemory [ebx] modify exact [eax ebx];

extern signed char multiflag, multiwhat, multipos, multiwho;
extern short lifetime[], global_random;
extern unsigned char earthquaketime, rtsplaying, everyothertime, networkmode, syncval[][256];
extern long quotebotgoal, quotebot, screen_size, show_shareware, randomseed;
extern unsigned long syncvalhead[];
extern char fta_quotes[][64], buf[];
extern char remote_saved[], local_saved[], remote_loaded[], local_loaded[];
extern char quit_notice[], player_left[], master_left[];
extern int saveplayer(signed char), loadplayer(signed char);
extern char *strcpy(char *, const char *), *strcat(char *, const char *);
extern void FTA(short, struct Player *), adduserquote(char *);
extern int sprintf(char *, const char *, ...);
extern void updateinterpolations(void), gameexit(char *);
extern void sound(short), vscrn(void), quickkill(struct Player *), setpal(struct Player *);
extern int deletesprite(short), krand(void);
extern void movedummyplayers(void), cheatkeys(short), processinput(short), checksectors(short);
extern void movefta(void), moveweapons(void), movetransports(void), moveplayers(void),
    movefallers(void);
extern void moveexplosions(void), moveactors(void), moveeffectors(void), movestandables(void);
extern void doanimations(void), movefx(void);
extern void animatewalls(void), movecyclers(void), pan3dsound(void);

char opendemoread(char which_demo)
{
    char *d = demo_template;
    char ver;
    short i;

    if (which_demo == 10)
        d[4] = 'x';
    else
        d[4] = '0' + which_demo;
    reccnt = 0;
    if (which_demo == 1 && firstdemofile[0] != 0) {
        if ((recfilep = kopen4load(firstdemofile, loadfromgrouponly)) == -1)
            return 0;
    } else if ((recfilep = kopen4load(d, loadfromgrouponly)) == -1)
        return 0;

    /* Several long settings keep their original upper bytes. */
    kread(recfilep, &reccnt, sizeof(long));
    kread(recfilep, &ver, sizeof(char));
    if (ver != BYTEVERSION) {
        kclose(recfilep);
        return 0;
    }
    kread(recfilep, (char *)&volume_number, sizeof(char));
    kread(recfilep, (char *)&level_number, sizeof(char));
    kread(recfilep, (char *)&player_skill, sizeof(char));
    kread(recfilep, (char *)&m_coop, sizeof(char));
    kread(recfilep, (char *)&m_ffire, sizeof(char));
    kread(recfilep, (short *)&multimode, sizeof(short));
    kread(recfilep, (short *)&m_monsters_off, sizeof(short));
    kread(recfilep, (long *)&m_respawn_monsters, sizeof(long));
    kread(recfilep, (long *)&m_respawn_items, sizeof(long));
    kread(recfilep, (long *)&m_respawn_inventory, sizeof(long));
    kread(recfilep, (long *)&playerai, sizeof(long));
    kread_counted(recfilep, (char *)&player_names[0][0], sizeof(player_names), 1);
    kread(recfilep, (long *)&auto_run, sizeof(long));
    kread(recfilep, (char *)boardfilename, sizeof(boardfilename));
    if (boardfilename[0] != 0) {
        m_level_number = 7;
        m_volume_number = 0;
    }
    for (i = 0; i < multimode; i++)
        kread_counted(recfilep, (long *)&ps[i].aim_mode, sizeof(char), 1);
    god = cashman = eog = showallmap = 0;
    clipping = scrollmode = overhead_on = 0;
    showweapons = pause_on = auto_run = 0;
    newgame(volume_number, level_number, player_skill);
    return 1;
}

void opendemowrite(void)
{
    char *d = demo_out;
    long dummylong = 0;
    char ver;
    short i;

    if (recstat == 2)
        kclose(recfilep);
    ver = BYTEVERSION;
    if ((frecfilep = fopen(d, demo_write)) == 0)
        return;
    fwrite(&dummylong, 4, 1, frecfilep);
    fwrite(&ver, sizeof(char), 1, frecfilep);
    fwrite((char *)&volume_number, sizeof(char), 1, frecfilep);
    fwrite((char *)&level_number, sizeof(char), 1, frecfilep);
    fwrite((char *)&player_skill, sizeof(char), 1, frecfilep);
    fwrite((char *)&m_coop, sizeof(char), 1, frecfilep);
    fwrite((char *)&m_ffire, sizeof(char), 1, frecfilep);
    fwrite((short *)&multimode, sizeof(short), 1, frecfilep);
    fwrite((short *)&m_monsters_off, sizeof(short), 1, frecfilep);
    fwrite((long *)&m_respawn_monsters, sizeof(long), 1, frecfilep);
    fwrite((long *)&m_respawn_items, sizeof(long), 1, frecfilep);
    fwrite((long *)&m_respawn_inventory, sizeof(long), 1, frecfilep);
    fwrite((long *)&playerai, sizeof(long), 1, frecfilep);
    fwrite((char *)&player_names[0][0], sizeof(player_names), 1, frecfilep);
    fwrite((long *)&auto_run, sizeof(long), 1, frecfilep);
    fwrite((char *)boardfilename, sizeof(boardfilename), 1, frecfilep);
    for (i = 0; i < multimode; i++)
        fwrite((long *)&ps[i].aim_mode, sizeof(char), 1, frecfilep);
    totalreccnt = 0;
    reccnt = 0;
}

/* Each frame stores one packed input per connected player. */
void record(void)
{
    short i;

    for (i = connecthead; i >= 0; i = connectpoint2[i]) {
        copybufbyte(&sync[i], &recsync[reccnt], sizeof(input));
        reccnt++;
        totalreccnt++;
        if (reccnt >= RECSYNCBUFSIZ) {
            dfwrite(recsync, sizeof(input) * multimode, reccnt / multimode, frecfilep);
            reccnt = 0;
        }
    }
}

void closedemowrite(void)
{
    if (recstat == 1) {
        /* Only a nonempty final block rewrites the count and clears
         * the two recording flags. */
        if (reccnt > 0) {
            dfwrite(recsync, sizeof(input) * multimode, reccnt / multimode, frecfilep);
            fseek(frecfilep, 0L, 0);
            fwrite(&totalreccnt, sizeof(long), 1, frecfilep);
            recstat = m_recstat = 0;
        }
        fclose(frecfilep);
    }
}

long playback(void)
{
    long i, j, l, t;
    char foundemo;

    if (ready2send)
        return 0;
    foundemo = 0;
RECHECK:
    in_menu = ps[myconnectindex].gm & MODE_MENU;
    text_changed = NUMPAGES;
    status_changed = NUMPAGES;
    flushperms();
    if (numplayers < 2)
        foundemo = opendemoread(which_demo);

    if (foundemo == 0) {
        if (which_demo > 1) {
            which_demo = 1;
            goto RECHECK;
        }
        for (t = 0; t < 63; t += 7)
            palto(0, 0, 0, t);
        drawbackground();
        menus();
        ps[myconnectindex].palette = palette;
        nextpage();
        for (t = 63; t > 0; t -= 7)
            palto(0, 0, 0, t);
        reccnt = 0;
    } else {
        recstat = 2;
        which_demo++;
        if (which_demo == 10)
            which_demo = 1;
        enterlevel(MODE_DEMO);
    }
    if (foundemo == 0 || in_menu || KB_KeyWaiting() || numplayers > 1) {
        FX_StopAllSounds();
        clearsoundlocks();
        ps[myconnectindex].gm |= MODE_MENU;
    }
    ready2send = 0;
    i = 0;
    KB_FlushKeyboardQueue();

    while (reccnt > 0 || foundemo == 0) {
        if (foundemo) {
            while (totalclock >= ADD(lockclock, TICSPERFRAME)) {
                if ((i == 0) || (i >= RECSYNCBUFSIZ)) {
                    i = 0;
                    l = min(reccnt, RECSYNCBUFSIZ);
                    kdfread(recsync, sizeof(input) * multimode, l / multimode, recfilep);
                }
                for (j = connecthead; j >= 0; j = connectpoint2[j]) {
                    copybufbyte(&recsync[i], &inputfifo[movefifoend[j] & (MOVEFIFOSIZ - 1)][j],
                                sizeof(input));
                    movefifoend[j] += 1u;
                    i++;
                    reccnt--;
                }
                domovethings();
            }
        }
        if (foundemo == 0)
            drawbackground();
        else {
            nonsharedkeys();
            j = min(
                max((long)((totalclock - (unsigned long)lockclock) * (65536 / TICSPERFRAME)), 0),
                65536);
            displayrooms(screenpeek, j);
            displayrest(j);
            if (multimode > 1 && ps[myconnectindex].gm)
                getpackets();
        }
        if ((ps[myconnectindex].gm & MODE_MENU) && (ps[myconnectindex].gm & MODE_EOL))
            goto RECHECK;
        if (escape_pressed) {
            escape_pressed = 0;
            FX_StopAllSounds();
            clearsoundlocks();
            ps[myconnectindex].gm |= MODE_MENU;

            intomenusounds();
        }

        if (ps[myconnectindex].gm & MODE_TYPE) {
            typemode();
            if ((ps[myconnectindex].gm & MODE_TYPE) != MODE_TYPE)
                ps[myconnectindex].gm = MODE_MENU;
        } else {
            menus();
            if (multimode > 1) {
                ControlInfo noshareinfo;
                CONTROL_GetInput(&noshareinfo);
                if (BUTTON(gamefunc_SendMessage)) {
                    KB_FlushKeyboardQueue();
                    CONTROL_ClearButton(gamefunc_SendMessage);
                    ps[myconnectindex].gm = MODE_TYPE;
                    typebuf[0] = 0;
                    inputloc = 0;
                }
            }
        }
        operatefta();
        if (last_camsprite != camerasprite) {
            last_camsprite = camerasprite;
            camera_time = ADD(totalclock, TICRATE * 2);
        }
        getpackets();
        nextpage();
        if (ps[myconnectindex].gm == MODE_END || ps[myconnectindex].gm == MODE_GAME) {
            if (foundemo)
                kclose(recfilep);
            return 0;
        }
    }
    kclose(recfilep);
    if (ps[myconnectindex].gm & MODE_MENU)
        goto RECHECK;
    return 1;
}

char moveloop(void)
{
    long i;
    if (numplayers > 1)
        while (fakemovefifoplc < movefifoend[myconnectindex])
            fakedomovethings();
    getpackets();
    if (numplayers < 2)
        bufferjitter = 0;

    while (DIFF(movefifoend[myconnectindex], movefifoplc) > bufferjitter) {
        for (i = connecthead; i >= 0; i = connectpoint2[i])
            if (movefifoplc == movefifoend[i])
                break;
        if (i >= 0)
            break;
        if (domovethings())
            return 1;
    }
    return 0;
}

/* Replay local input if the accepted position differs from the prediction. */
void fakedomovethingscorrect(void)
{
    long i;
    struct Player *p;

    if (numplayers < 2)
        return;
    i = ((movefifoplc - 1u) & (MOVEFIFOSIZ - 1));
    p = &ps[myconnectindex];
    if (p->posx == myxbak[i] && p->posy == myybak[i] && p->posz == myzbak[i] &&
        p->horiz == myhorizbak[i] && p->ang == myangbak[i])
        return;

    myx = p->posx;
    omyx = p->oposx;
    myxvel = p->posxv;
    myy = p->posy;
    omyy = p->oposy;
    myyvel = p->posyv;
    myz = p->posz;
    omyz = p->oposz;
    myzvel = p->poszv;
    myang = p->ang;
    omyang = p->oang;
    mycursectnum = p->cursectnum;
    myhoriz = p->horiz;
    omyhoriz = p->ohoriz;
    myhorizoff = p->horizoff;
    omyhorizoff = p->ohorizoff;
    myjumpingcounter = p->jumping_counter;
    myjumpingtoggle = p->jumping_toggle;
    myonground = p->on_ground;
    myhardlanding = p->hard_landing;
    myreturntocenter = p->return_to_center;

    fakemovefifoplc = movefifoplc;
    while (fakemovefifoplc < movefifoend[myconnectindex])
        fakedomovethings();
}

/* Predict just the local player, leaving the live sprite collision bits
 * unchanged when control returns. */
void fakedomovethings(void)
{
    input *syn;
    struct Player *p;
    long i, j, k, doubvel, fz, cz, hz, lz, x, y;
    unsigned long sb_snum;
    short psect, psectlotag, tempsect, backcstat;
    char shrunk, spritebridge;

    syn = &inputfifo[fakemovefifoplc & (MOVEFIFOSIZ - 1)][myconnectindex];
    p = &ps[myconnectindex];
    backcstat = sprite[p->i].cstat;
    sprite[p->i].cstat &= ~257;
    sb_snum = syn->bits;
    psect = mycursectnum;
    psectlotag = sector[psect].lotag;
    spritebridge = 0;
    shrunk = (sprite[p->i].yrepeat < 32);

    if (clipping == 0 &&
        (sector[psect].floorpicnum == MIRROR || psect < 0 || psect >= MAXSECTORS)) {
        myx = omyx;
        myy = omyy;
    } else {
        omyx = myx;
        omyy = myy;
    }
    omyhoriz = myhoriz;
    omyhorizoff = myhorizoff;
    omyz = myz;
    omyang = myang;

    getzrange(myx, myy, myz, psect, &cz, &hz, &fz, &lz, 163L, CLIPMASK0);
    j = getflorzofslope(psect, myx, myy);
    if ((lz & 49152) == 16384 && psectlotag == 1 && klabs(DIFF(myz, j)) > PHEIGHT + (16 << 8))
        psectlotag = 0;

    if (p->aim_mode == 0 && myonground && psectlotag != 2 && (sector[psect].floorstat & 2)) {
        x = myx + (unsigned long)(sintable[(myang + 512) & 2047] >> 5);
        y = myy + (unsigned long)(sintable[myang & 2047] >> 5);
        tempsect = psect;
        updatesector(x, y, &tempsect);
        if (tempsect >= 0) {
            k = getflorzofslope(psect, x, y);
            if (psect == tempsect)
                myhorizoff += mulscale16(DIFF(j, k), 160);
            else if (klabs(DIFF(getflorzofslope(tempsect, x, y), k)) <= (4 << 8))
                myhorizoff += mulscale16(DIFF(j, k), 160);
        }
    }
    if (myhorizoff > 0)
        myhorizoff -= ((myhorizoff >> 3) + 1);
    else if (myhorizoff < 0)
        myhorizoff += (((-myhorizoff) >> 3) + 1);

    if (hz >= 0 && (hz & 49152) == 49152) {
        hz &= (MAXSPRITES - 1);
        if (sprite[hz].statnum == 1 && sprite[hz].extra >= 0) {
            hz = 0;
            cz = getceilzofslope(psect, myx, myy);
        }
    }
    if (lz >= 0 && (lz & 49152) == 49152) {
        j = lz & (MAXSPRITES - 1);
        if ((sprite[j].cstat & 33) == 33) {
            psectlotag = 0;
            spritebridge = 1;
        }
        if (badguy(&sprite[j]) && sprite[j].xrepeat > 24 &&
            klabs(DIFF(sprite[p->i].z, sprite[j].z)) < (84 << 8)) {
            j = getangle(DIFF(sprite[j].x, myx), DIFF(sprite[j].y, myy));
            myxvel -= (unsigned long)sintable[(j + 512) & 2047] * 16;
            myyvel -= (unsigned long)sintable[j & 2047] * 16;
        }
    }

    if (sprite[p->i].extra <= 0) {
        if (psectlotag == 2) {
            if (p->on_warping_sector == 0) {
                if (klabs(DIFF(myz, fz)) > (PHEIGHT >> 1))
                    myz += 348ul;
            }
            clipmove(&myx, &myy, &myz, &mycursectnum, 0, 0, 164L, (4L << 8), (4L << 8), CLIPMASK0);
        }
        updatesector(myx, myy, &mycursectnum);
        pushmove(&myx, &myy, &myz, &mycursectnum, 128L, (4L << 8), (20L << 8), CLIPMASK0);
        myhoriz = 100;
        myhorizoff = 0;
        goto ENDFAKEPROCESSINPUT;
    }

    doubvel = TICSPERFRAME;
    if (p->on_crane >= 0)
        goto FAKEHORIZONLY;
    if (p->one_eighty_count < 0)
        myang += 128;
    i = 40;
    if (psectlotag == 2) {
        myjumpingcounter = 0;
        if (sb_snum & 1) {
            if (myzvel > 0)
                myzvel = 0;
            myzvel -= 348ul;
            if (myzvel < -(256 * 6))
                myzvel = -(256 * 6);
        } else if (sb_snum & (1 << 1)) {
            if (myzvel < 0)
                myzvel = 0;
            myzvel += 348ul;
            if (myzvel > (256 * 6))
                myzvel = (256 * 6);
        } else {
            if (myzvel < 0) {
                myzvel += 256ul;
                if (myzvel > 0)
                    myzvel = 0;
            }
            if (myzvel > 0) {
                myzvel -= 256ul;
                if (myzvel < 0)
                    myzvel = 0;
            }
        }
        if (myzvel > 2048)
            myzvel >>= 1;
        myz += (unsigned long)myzvel;
        if (myz > (DIFF(fz, 15 << 8)))
            myz += (unsigned long)(DIFF(DIFF(fz, 15 << 8), myz) >> 1);
        if (myz < (ADD(cz, 4 << 8))) {
            myz = ADD(cz, 4 << 8);
            myzvel = 0;
        }
    } else if (p->jetpack_on) {
        myonground = 0;
        myjumpingcounter = 0;
        myhardlanding = 0;
        if (p->jetpack_on < 11)
            myz -= (unsigned long)p->jetpack_on << 7;
        if (shrunk)
            j = 512;
        else
            j = 2048;
        if (sb_snum & 1)
            myz -= (unsigned long)j;
        if (sb_snum & (1 << 1))
            myz += (unsigned long)j;
        if (shrunk == 0 && (psectlotag == 0 || psectlotag == 2))
            k = 32;
        else
            k = 16;
        if (myz > (DIFF(fz, k << 8)))
            myz += (unsigned long)(DIFF(DIFF(fz, k << 8), myz) >> 1);
        if (myz < (ADD(cz, 18 << 8)))
            myz = ADD(cz, 18 << 8);
    } else if (psectlotag != 2) {
        if (psectlotag == 1 && p->spritebridge == 0) {
            if (shrunk == 0)
                i = 34;
            else
                i = 12;
        }
        if (myz < (DIFF(fz, i << 8)) && (floorspace(psect) | ceilingspace(psect)) == 0) {
            if ((sb_snum & 3) == 0 && myonground && (sector[psect].floorstat & 2) &&
                myz >= (DIFF(DIFF(fz, i << 8), 16 << 8)))
                myz = DIFF(fz, i << 8);
            else {
                myonground = 0;
                myzvel += (gc + 80u);
                if (myzvel >= (4096 + 2048))
                    myzvel = (4096 + 2048);
            }
        } else {
            if (psectlotag != 1 && psectlotag != 2 && myonground == 0 && myzvel > (6144 >> 1))
                myhardlanding = myzvel >> 10;
            myonground = 1;
            if (i == 40) {
                k = DIFF(DIFF(fz, i << 8), myz) >> 1;
                if (klabs(k) < 256)
                    k = 0;
                myz += (unsigned long)k;
                myzvel -= 768ul;
                if (myzvel < 0)
                    myzvel = 0;
            } else if (myjumpingcounter == 0) {
                myz += (unsigned long)(DIFF(DIFF(fz, i << 7), myz) >> 1);
                if (p->on_warping_sector == 0 && myz > DIFF(fz, 16 << 8)) {
                    myz = DIFF(fz, 16 << 8);
                    myzvel >>= 1;
                }
            }
            if (sb_snum & 2)
                myz += (2048 + 768);
            if ((sb_snum & 1) == 0 && myjumpingtoggle == 1)
                myjumpingtoggle = 0;
            else if ((sb_snum & 1) && myjumpingtoggle == 0) {
                if (myjumpingcounter == 0)
                    if ((DIFF(fz, cz)) > (56 << 8)) {
                        myjumpingcounter = 1;
                        myjumpingtoggle = 1;
                    }
            }
            if (myjumpingcounter && (sb_snum & 1) == 0)
                myjumpingcounter = 0;
        }
        if (myjumpingcounter) {
            if ((sb_snum & 1) == 0 && myjumpingtoggle == 1)
                myjumpingtoggle = 0;
            if (myjumpingcounter < (1024 + 256)) {
                if (psectlotag == 1 && myjumpingcounter > 768) {
                    myjumpingcounter = 0;
                    myzvel = -512;
                } else {
                    myzvel -=
                        (unsigned long)(sintable[(2048 - 128 + myjumpingcounter) & 2047] / 12);
                    myjumpingcounter += 180;
                    myonground = 0;
                }
            } else {
                myjumpingcounter = 0;
                myzvel = 0;
            }
        }
        myz += (unsigned long)myzvel;
        if (myz < (ADD(cz, 4 << 8))) {
            myjumpingcounter = 0;
            if (myzvel < 0)
                myxvel = myyvel = 0;
            myzvel = 128;
            myz = ADD(cz, 4 << 8);
        }
    }

    if (p->fist_incs || p->transporter_hold > 2 || myhardlanding || p->access_incs > 0 ||
        p->knee_incs > 0 ||
        (p->curr_weapon == TRIPBOMB_WEAPON && p->kickback_pic > 1 && p->kickback_pic < 4)) {
        doubvel = 0;
        myxvel = 0;
        myyvel = 0;
    } else if (syn->avel) {
        long tempang;
        tempang = syn->avel * 2;
        if (psectlotag == 2)
            myang += (tempang - (tempang >> 3)) * sgn(doubvel);
        else
            myang += (tempang)*sgn(doubvel);
        myang &= 2047;
    }

    if (myxvel || myyvel || syn->fvel || syn->svel) {
        if (p->steroids_amount > 0 && p->steroids_amount < 400)
            doubvel <<= 1;
        myxvel += ((syn->fvel * doubvel) * 64u);
        myyvel += ((syn->svel * doubvel) * 64u);
        if ((p->curr_weapon == KNEE_WEAPON && p->kickback_pic > 10 && myonground) ||
            (myonground && (sb_snum & 2))) {
            myxvel = mulscale16(myxvel, DIFF(running_speed, 0x2000));
            myyvel = mulscale16(myyvel, DIFF(running_speed, 0x2000));
        } else {
            if (psectlotag == 2) {
                myxvel = mulscale16(myxvel, DIFF(running_speed, 0x1400));
                myyvel = mulscale16(myyvel, DIFF(running_speed, 0x1400));
            } else {
                myxvel = mulscale16(myxvel, running_speed);
                myyvel = mulscale16(myyvel, running_speed);
            }
        }
        if (integer_abs(myxvel) < 2048 && integer_abs(myyvel) < 2048)
            myxvel = myyvel = 0;
        if (shrunk) {
            myxvel =
                mulscale16(myxvel, (running_speed) - (running_speed >> 1) + (running_speed >> 2));
            myyvel =
                mulscale16(myyvel, (running_speed) - (running_speed >> 1) + (running_speed >> 2));
        }
    }

FAKEHORIZONLY:
    if (psectlotag == 1 || spritebridge == 1)
        i = (4L << 8);
    else
        i = (20L << 8);
    clipmove(&myx, &myy, &myz, &mycursectnum, myxvel, myyvel, 164L, 4L << 8, i, CLIPMASK0);
    pushmove(&myx, &myy, &myz, &mycursectnum, 164L, 4L << 8, 4L << 8, CLIPMASK0);
    if (p->jetpack_on == 0 && psectlotag != 1 && psectlotag != 2 && shrunk)
        myz += 30ul << 8;

    if ((sb_snum & (1 << 18)) || myhardlanding)
        myreturntocenter = 9;
    if (sb_snum & (1 << 13)) {
        myreturntocenter = 9;
        if (sb_snum & (1 << 5))
            myhoriz += 6;
        myhoriz += 6;
    } else if (sb_snum & (1 << 14)) {
        myreturntocenter = 9;
        if (sb_snum & (1 << 5))
            myhoriz -= 6;
        myhoriz -= 6;
    } else if (sb_snum & (1 << 3)) {
        if (sb_snum & (1 << 5))
            myhoriz += 6;
        myhoriz += 6;
    } else if (sb_snum & (1 << 4)) {
        if (sb_snum & (1 << 5))
            myhoriz -= 6;
        myhoriz -= 6;
    }

    if (myreturntocenter > 0)
        if ((sb_snum & (1 << 13)) == 0 && (sb_snum & (1 << 14)) == 0) {
            myreturntocenter--;
            myhoriz += 33 - (myhoriz / 3);
        }
    if (p->aim_mode)
        myhoriz += syn->horz >> 1;
    else {
        if (myhoriz > 95 && myhoriz < 105)
            myhoriz = 100;
        if (myhorizoff > -5 && myhorizoff < 5)
            myhorizoff = 0;
    }
    if (myhardlanding > 0) {
        myhardlanding--;
        myhoriz -= (myhardlanding << 4);
    }
    if (myhoriz > 299)
        myhoriz = 299;
    else if (myhoriz < -99)
        myhoriz = -99;
    if (p->knee_incs > 0) {
        myhoriz -= 48;
        myreturntocenter = 9;
    }

ENDFAKEPROCESSINPUT:
    myxbak[fakemovefifoplc & (MOVEFIFOSIZ - 1)] = myx;
    myybak[fakemovefifoplc & (MOVEFIFOSIZ - 1)] = myy;
    myzbak[fakemovefifoplc & (MOVEFIFOSIZ - 1)] = myz;
    myangbak[fakemovefifoplc & (MOVEFIFOSIZ - 1)] = myang;
    myhorizbak[fakemovefifoplc & (MOVEFIFOSIZ - 1)] = myhoriz;
    fakemovefifoplc += 1u;
    sprite[p->i].cstat = backcstat;
}

/* Handle pending save/load commands before accepting the next frame. */
char domovethings(void)
{
    short i, j;
    unsigned char ch;

    for (i = connecthead; i >= 0; i = connectpoint2[i])
        if (sync[i].bits & (1 << 17)) {
            multiflag = 2;
            multiwhat = (sync[i].bits >> 18) & 1;
            multipos = (unsigned)(sync[i].bits >> 19) & 15;
            multiwho = i;
            if (multiwhat) {
                saveplayer(multipos);
                multiflag = 0;
                if (multiwho != myconnectindex) {
                    strcpy(fta_quotes[122], &player_names[multiwho][0]);
                    strcat(fta_quotes[122], remote_saved);
                    FTA(122, &ps[myconnectindex]);
                } else {
                    strcpy(fta_quotes[122], local_saved);
                    FTA(122, &ps[myconnectindex]);
                }
                break;
            } else {
                j = loadplayer(multipos);
                multiflag = 0;
                if (j == 0) {
                    if (multiwho != myconnectindex) {
                        strcpy(fta_quotes[122], &player_names[multiwho][0]);
                        strcat(fta_quotes[122], remote_loaded);
                        FTA(122, &ps[myconnectindex]);
                    } else {
                        strcpy(fta_quotes[122], local_loaded);
                        FTA(122, &ps[myconnectindex]);
                    }
                    return 1;
                }
            }
        }

    camerasprite = -1;
    lockclock += (unsigned long)TICSPERFRAME;
    if (earthquaketime > 0)
        earthquaketime--;
    if (rtsplaying > 0)
        rtsplaying--;
    for (i = 0; i < MAXUSERQUOTES; i++)
        if (lifetime[i]) {
            lifetime[i]--;
            if (!lifetime[i])
                text_changed = NUMPAGES;
        }
    if ((klabs(DIFF(quotebotgoal, quotebot)) <= 16) && (screen_size <= 8))
        quotebot += (unsigned long)ksgn(DIFF(quotebotgoal, quotebot));
    else
        quotebot = quotebotgoal;
    if (show_shareware > 0) {
        show_shareware--;
        if (show_shareware == 0) {
            status_changed = NUMPAGES;
            text_changed = NUMPAGES;
        }
    }

    everyothertime++;
    for (i = connecthead; i >= 0; i = connectpoint2[i])
        copybufbyte(&inputfifo[movefifoplc & (MOVEFIFOSIZ - 1)][i], &sync[i], sizeof(input));
    movefifoplc += 1u;
    updateinterpolations();
    j = -1;
    for (i = connecthead; i >= 0; i = connectpoint2[i]) {
        if ((sync[i].bits & (1 << 26)) == 0) {
            j = i;
            continue;
        }
        closedemowrite();
        if (i == myconnectindex)
            gameexit(quit_notice);
        if (screenpeek == i) {
            screenpeek = connectpoint2[i];
            if (screenpeek < 0)
                screenpeek = connecthead;
        }
        if (i == connecthead)
            connecthead = connectpoint2[connecthead];
        else
            connectpoint2[j] = connectpoint2[i];
        numplayers--;
        multimode--;
        if (numplayers < 2)
            sound(GENERIC_AMBIENCE17);
        text_changed = NUMPAGES;
        status_changed = NUMPAGES;
        vscrn();
        sprintf(buf, player_left, player_names[i]);
#ifdef GAME_UPDATE
        /* The update uses the shared palette return stub on disconnect. */
        setpal(&ps[i]);
#else
        quickkill(&ps[i]);
#endif
        deletesprite(ps[i].i);
        adduserquote(buf);
        if (j < 0 && networkmode == 0)
            gameexit(master_left);
    }

    if ((numplayers >= 2) && ((movefifoplc & 7) == 7)) {
        ch = (unsigned char)randomseed;
        for (i = connecthead; i >= 0; i = connectpoint2[i])
            ch += (((unsigned long)ps[i].posx + ps[i].posy + ps[i].posz + ps[i].ang + ps[i].horiz) &
                   255);
        syncval[myconnectindex][syncvalhead[myconnectindex] & (MOVEFIFOSIZ - 1)] = ch;
        syncvalhead[myconnectindex]++;
    }

    if (recstat == 1)
        record();
    if (pause_on == 0) {
        global_random = krand();
        movedummyplayers();
    }
    for (i = connecthead; i >= 0; i = connectpoint2[i]) {
        cheatkeys(i);
        if (pause_on == 0) {
            processinput(i);
            checksectors(i);
        }
    }
    if (pause_on == 0) {
        movefta();
        moveweapons();
        movetransports();
        moveplayers();
        movefallers();
        moveexplosions();
        moveactors();
        moveeffectors();
        movestandables();
        doanimations();
        movefx();
    }

    fakedomovethingscorrect();
    if ((everyothertime & 1) == 0) {
        animatewalls();
        movecyclers();
        pan3dsound();
    }
    return 0;
}

/* Each page has a separate key wait that keeps servicing game packets. */
void doorders(void)
{
    short i;

    setview(0, 0, xdim - 1, ydim - 1);

    for (i = 0; i < 63; i += 7)
        palto(0, 0, 0, i);
    ps[myconnectindex].palette = palette;
    totalclock = 0;
    KB_FlushKeyboardQueue();
    rotatesprite(0, 0, 65536L, 0, ORDERING, 0, 0, 2 + 8 + 16 + 64, 0, 0, xdim - 1, ydim - 1);
    nextpage();
    for (i = 63; i > 0; i -= 7)
        palto(0, 0, 0, i);
    totalclock = 0;
    while (!KB_KeyWaiting())
        getpackets();

    for (i = 0; i < 63; i += 7)
        palto(0, 0, 0, i);
    totalclock = 0;
    KB_FlushKeyboardQueue();
    rotatesprite(0, 0, 65536L, 0, ORDERING + 1, 0, 0, 2 + 8 + 16 + 64, 0, 0, xdim - 1, ydim - 1);
    nextpage();
    for (i = 63; i > 0; i -= 7)
        palto(0, 0, 0, i);
    totalclock = 0;
    while (!KB_KeyWaiting())
        getpackets();

    for (i = 0; i < 63; i += 7)
        palto(0, 0, 0, i);
    totalclock = 0;
    KB_FlushKeyboardQueue();
    rotatesprite(0, 0, 65536L, 0, ORDERING + 2, 0, 0, 2 + 8 + 16 + 64, 0, 0, xdim - 1, ydim - 1);
    nextpage();
    for (i = 63; i > 0; i -= 7)
        palto(0, 0, 0, i);
    totalclock = 0;
    while (!KB_KeyWaiting())
        getpackets();

    for (i = 0; i < 63; i += 7)
        palto(0, 0, 0, i);
    totalclock = 0;
    KB_FlushKeyboardQueue();
    rotatesprite(0, 0, 65536L, 0, ORDERING + 3, 0, 0, 2 + 8 + 16 + 64, 0, 0, xdim - 1, ydim - 1);
    nextpage();
    for (i = 63; i > 0; i -= 7)
        palto(0, 0, 0, i);
    totalclock = 0;
    while (!KB_KeyWaiting())
        getpackets();
}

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

/* EPB adaptation of GAME.C displayrest. The viewed player can differ
 * from the local player who controls the menus and crosshair. */
#include "player.h"
#include "world.h"
#include "actmul.h"

#define MODE_MENU 1
#define MODE_GAME 4
#define MODE_TYPE 16
#define TEXTSTORY 3280
#define F1HELP 2445
#define CROSSHAIR 2523
#define min(a, b) ((a) < (b) ? (a) : (b))
#define max(a, b) ((a) > (b) ? (a) : (b))

extern short screenpeek, myconnectindex, numplayers, camerasprite, pause_on;
extern short myang, omyang, sintable[];
extern long myx, myy, omyx, omyy;
extern volatile long totalclock;
extern long brightness, xdim, ydim, multimode, recstat, ototalclock;
extern long fola, folx, foly, folavel, folfvel;
extern long screen_size, volume_number, level_number;
extern long current_menu, cameraclock, cameradist;
extern long windowx1, windowx2, windowy1, windowy2, crosshair;
extern long coords_enabled, tickrate;
/* The keyboard interrupt updates the Escape slot. */
extern volatile unsigned char escape_pressed;
extern unsigned char ready2send, show_help, restorepalette;
extern unsigned char show2dsector[], overhead_on, scrollmode, last_tile_lock;
extern char volume_names[][33], level_names[][33], empty[], game_paused[];

extern void palto(char, char, char, long);
extern void setbrightness(long, unsigned char *);
extern void rotatesprite(long, long, long, short, short, signed char, unsigned char, int, long,
                         long, long, long);
extern void gameexit(char *);
extern void vscrn(void);
extern void cameratext(short);
extern void displayweapon(short);
extern void show_teams(void);
extern void display_panel(int, int);
extern void displaymasks(short);
extern void moveclouds(void);
extern void dointerpolations(long);
extern void restoreinterpolations(void);
extern void clearview(long);
extern void drawmapview(long, long, long, long);
extern void drawoverheadmap(long, long, long, short);
extern unsigned mini_text(unsigned, unsigned, char *, unsigned char, unsigned char);
extern void operatefta(void);
extern void FX_StopAllSounds(void);
extern void clearsoundlocks(void);
extern void intomenusounds(void);
extern void cmenu(short);
extern void typemode(void);
extern void menus(void);
extern int menutext(int, int, short, short, char *);
extern void coords(short);
extern void tics(void);

/* Wrap positions at 32 bits and interpolate angles through the shorter arc. */
#define MAP_POS(old, now, ratio)                                                                   \
    ((long)((old) + (unsigned long)mulscale16((long)((now) - (unsigned long)(old)), (ratio))))
#define MAP_ANG(old, now, ratio)                                                                   \
    ((old) + mulscale16((long)((((now) + 1024 - (old)) & 2047) - 1024), (ratio)))
#define PAN(phase)                                                                                 \
    ((unsigned long)((long)((unsigned long)folfvel *                                               \
                            sintable[((phase) - (unsigned long)fola) & 2047]) >>                   \
                     14))

void displayrest(long smoothratio)
{
    long a, i, j;
    struct Player *pp;
    walltype *wal;
    long cposx, cposy, cang;

    pp = &ps[screenpeek];

    if (pp->pals_time > 0 && pp->loogcnt == 0) {
        palto(pp->pals[0], pp->pals[1], pp->pals[2], pp->pals_time | 128);

        restorepalette = 1;
    } else if (restorepalette) {
        setbrightness(brightness >> 2, pp->palette);
        restorepalette = 0;
    } else if (pp->loogcnt > 0)
        palto(0, 64, 0, (pp->loogcnt >> 1) + 128);

    if (show_help) {
        switch (show_help) {
        case 1:
            rotatesprite(0, 0, 65536L, 0, TEXTSTORY, 0, 0, 10 + 16 + 64, 0, 0, xdim - 1, ydim - 1);
            break;
        case 2:
            rotatesprite(0, 0, 65536L, 0, F1HELP, 0, 0, 10 + 16 + 64, 0, 0, xdim - 1, ydim - 1);
            break;
        }

        if (escape_pressed) {
            /* EPB calls gameexit with an empty string before clearing Escape. */
            gameexit(empty);
            escape_pressed = 0;
            show_help = 0;
            if (multimode < 2 && recstat != 2) {
                ready2send = 1;
                totalclock = ototalclock;
            }
            vscrn();
        }
        return;
    }

    /* Reveal the current sector and open neighbors seen through both sides of a wall. */
    i = pp->cursectnum;
    show2dsector[i >> 3] |= (1 << (i & 7));
    wal = &wall[sector[i].wallptr];
    for (j = sector[i].wallnum; j > 0; j--, wal++) {
        i = wal->nextsector;
        if (i < 0)
            continue;
        if (wal->cstat & 0x0071)
            continue;
        if (wall[wal->nextwall].cstat & 0x0071)
            continue;
        if (sector[i].lotag == 32767)
            continue;
        if (sector[i].ceilingz >= sector[i].floorz)
            continue;
        show2dsector[i >> 3] |= (1 << (i & 7));
    }

    if (camerasprite == -1) {
        if (overhead_on != 2) {
            if (pp->newowner >= 0)
                cameratext(pp->newowner);
            else {
                /* Watcom keeps the panel Y coordinate in EDX across both calls. */
                displayweapon(screenpeek);
                show_teams();
                display_panel(270, 150);
                if (pp->over_shoulder_on == 0)
                    displaymasks(screenpeek);
            }
            moveclouds();
        }

        if (overhead_on > 0) {
            smoothratio = min(max(smoothratio, 0), 65536);
            dointerpolations(smoothratio);
            if (scrollmode == 0) {
                if (pp->newowner == -1) {
                    if (screenpeek == myconnectindex && numplayers > 1) {
                        cposx = MAP_POS(omyx, myx, smoothratio);
                        cposy = MAP_POS(omyy, myy, smoothratio);
                        cang = MAP_ANG(omyang, myang, smoothratio);
                    } else {
                        cposx = MAP_POS(pp->oposx, pp->posx, smoothratio);
                        cposy = MAP_POS(pp->oposy, pp->posy, smoothratio);
                        cang = MAP_ANG(pp->oang, pp->ang, smoothratio);
                    }
                } else {
                    cposx = pp->oposx;
                    cposy = pp->oposy;
                    cang = pp->oang;
                }
            } else {
                fola += (unsigned long)(folavel >> 3);
                folx += PAN(512 + 2048);
                foly += PAN(1024);

                cposx = folx;
                cposy = foly;
                cang = fola;
            }

            if (overhead_on == 2) {
                clearview(0L);
                drawmapview(cposx, cposy, pp->zoom, cang);
            }
            drawoverheadmap(cposx, cposy, pp->zoom, cang);

            restoreinterpolations();

            if (overhead_on == 2) {
                if (screen_size > 0)
                    a = 147;
                else
                    a = 182;

                mini_text(1, a + 6, volume_names[volume_number], 0, 2 + 8 + 16);
                mini_text(1, a + 12, level_names[volume_number * 11 + level_number], 0, 2 + 8 + 16);
            }
        }
    }

    rotatesprite(47L << 16, 179L << 16, 65536L, 0, 14, 0, 0, 0, 0, 0, xdim - 1, ydim - 1);
    operatefta();

    if (escape_pressed && overhead_on == 0 && show_help == 0 && ps[myconnectindex].newowner == -1) {
        if ((ps[myconnectindex].gm & MODE_MENU) == MODE_MENU && current_menu < 51) {
            escape_pressed = 0;
            ps[myconnectindex].gm &= ~MODE_MENU;
            if (multimode < 2 && recstat != 2) {
                ready2send = 1;
                totalclock = ototalclock;
                cameraclock = totalclock;
                cameradist = 65536L;
            }
            last_tile_lock = 199;
            vscrn();
        } else if ((ps[myconnectindex].gm & MODE_MENU) != MODE_MENU &&
                   ps[myconnectindex].newowner == -1 &&
                   (ps[myconnectindex].gm & MODE_TYPE) != MODE_TYPE) {
            escape_pressed = 0;
            FX_StopAllSounds();
            clearsoundlocks();
            intomenusounds();

            ps[myconnectindex].gm |= MODE_MENU;

            if (multimode < 2 && recstat != 2)
                ready2send = 0;

            if (ps[myconnectindex].gm & MODE_GAME)
                cmenu(500);
            else
                cmenu(0);
            screenpeek = myconnectindex;
        }
    }

    if (ps[myconnectindex].newowner == -1 && overhead_on == 0 && crosshair && camerasprite == -1)
        rotatesprite((160ul - (ps[myconnectindex].look_ang >> 1)) << 16, 100L << 16, 65536L, 0,
                     CROSSHAIR, 0, 0, 2 + 1, windowx1, windowy1, windowx2, windowy2);

    if (ps[myconnectindex].gm & MODE_TYPE)
        typemode();
    else
        menus();

    if (pause_on == 1 && (ps[myconnectindex].gm & MODE_MENU) == 0)
        menutext(160, 100, 0, 0, game_paused);

    if (coords_enabled)
        coords(screenpeek);
    if (tickrate)
        tics();
}

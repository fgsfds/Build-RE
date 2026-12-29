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

/* EPB adaptation of GAME.C. Text mode uses the DOS colour text
 * aperture. The two file names belong to the original string pool. */
#include "hudabi.h"
#include "player.h"

struct Stream;
extern short myconnectindex, numplayers;
extern unsigned char palette[];
extern long recstat;
extern struct Stream *frecfilep;
extern char bin_name[], temp_name[];
extern long kopen4load(char *, char);
extern long kread(long, void *, long);
extern void kclose(long);
extern void leave_session(void), uninitmultiplayers(void), closedemowrite(void);
extern int close_file(struct Stream *);
extern void Shutdown(void), uninitgroupfile(void);
extern int unlink(const char *);
extern void exit_program(int);
void setvmode(long);
#pragma aux setvmode = "int 0x10" parm [eax];

void binscreen(void)
{
    long fil = kopen4load(bin_name, 1);
    if (fil == -1)
        return;
    kread(fil, (char *)0xb8000, 4000);
    kclose(fil);
}

void gameexit(char *t)
{
    if (*t)
        ps[myconnectindex].palette = palette;
    if (numplayers > 1) {
        leave_session();
        uninitmultiplayers();
    }
    if (recstat == 1)
        closedemowrite();
    else if (recstat == 2)
        close_file(frecfilep);
    Shutdown();
    setvmode(3);
    uninitgroupfile();
    unlink(temp_name);
    exit_program(0);
}

extern long KB_KeyWaiting(void);
extern char KB_Getch(void);
extern volatile unsigned char KB_KeyDown[];
extern int ascii_upper(int);
extern unsigned game_text(unsigned, unsigned, char *, unsigned char, short);

extern short sintable[], inputloc;
extern volatile unsigned long totalclock;
#define asc_Enter 13
#define asc_Escape 27
#define SPINNINGNUKEICON 2813

/* Both direct callers reserve room for the terminator. Chat passes
 * 30, and the saved-name entry passes 19 with drawing disabled (999).
 * The masked path (998) assumes at most 40 characters. */
short strget(short x, short y, char *t, short dalen, short c)
{
    short ch, scan;

    while (KB_KeyWaiting()) {
        ch = KB_Getch();
        if (ch == 0) {
            scan = KB_Getch();
            if (scan == 104)
                return 1;
            continue;
        }
        if (ch == 8) {
            if (inputloc > 0) {
                inputloc--;
                t[inputloc] = 0;
            }
        } else if (ch == asc_Enter) {
            KB_KeyDown[28] = 0;
            KB_KeyDown[104] = 0;
            return 1;
        } else if (ch == asc_Escape) {
            KB_KeyDown[1] = 0;
            return -1;
        } else if (ch >= 32 && inputloc < dalen && ch < 127) {
            ch = ascii_upper(ch);
            t[inputloc] = ch;
            t[inputloc + 1] = 0;
            inputloc++;
        }
    }

    if (c == 999)
        return 0;
    if (c == 998) {
        char mask[41], ii;
        for (ii = 0; ii < inputloc; ii++)
            mask[ii] = '*';
        mask[ii] = 0;
        x = game_text(x, y, mask, c, 2 + 8 + 16);
    } else
        x = game_text(x, y, t, c, 2 + 8 + 16);
    c = 4 - (sintable[(totalclock << 4) & 2047] >> 11);
    draw_hud_sprite((long)((unsigned)(x + 8) << 16), (long)((unsigned)(y + 4) << 16), 32768L, 0,
                    SPINNINGNUKEICON + (((long)totalclock >> 3) % 7), c, 0, 2 + 8, 0, 0,
                    xdim - 1, ydim - 1);
    return 0;
}

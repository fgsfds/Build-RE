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

/* EPB adaptation of GAME.C. Offsets come from EPB's packed records.
 * The four chat slots share storage with post_message in display.c. */
#include "hudabi.h"

#pragma pack(push, 1)
struct Player {
    unsigned char before_fta[812];
    short fta, ftq;
    unsigned char before_mode[114];
    unsigned char gm;
    unsigned char before_palette[66];
    unsigned char *palette;
    unsigned char after_palette[13];
};
#pragma pack(pop)
typedef char player_size[sizeof(struct Player) == 1014 ? 1 : -1];

extern struct Player ps[];
extern long screen_size, coop, multimode, fta_on;
extern unsigned char text_changed, status_changed;
extern short myconnectindex, screenpeek, connecthead, connectpoint2[];
extern char messages[4][128], fta_quotes[][64];
extern short lifetime[4];
extern long quotebot, quotebotgoal;
extern unsigned game_text(unsigned, unsigned, char *, unsigned char, short);

#define MODE_TYPE 16
#define MAXUSERQUOTES 4
#define NUMPAGES 1
#define min(a, b) ((a) < (b) ? (a) : (b))
void operatefta(void)
{
    long i, j, k;

    if (screen_size > 0)
        j = 200 - 45;
    else
        j = 200 - 8;
    quotebot = min(quotebot, j);
    quotebotgoal = min(quotebotgoal, j);
    if (ps[myconnectindex].gm & MODE_TYPE)
        j -= 8;
    quotebotgoal = j;
    j = quotebot;
    for (i = 0; i < MAXUSERQUOTES; i++) {
        k = lifetime[i];
        if (k <= 0)
            break;

        if (k > 4)
            game_text(320 >> 1, j, messages[i], 0, 2 + 8 + 16);
        else if (k > 2)
            game_text(320 >> 1, j, messages[i], 0, 2 + 8 + 16 + 1);
        else
            game_text(320 >> 1, j, messages[i], 0, 2 + 8 + 16 + 1 + 32);
        j -= 8;
    }

    if (ps[screenpeek].fta <= 1)
        return;

    if (coop != 1 && screen_size > 0 && multimode > 1) {
        j = 0;
        k = 8;
        for (i = connecthead; i >= 0; i = connectpoint2[i])
            if (i > j)
                j = i;

        if (j >= 4 && j <= 8)
            k += 8;
        else if (j > 8 && j <= 12)
            k += 16;
        else if (j > 12)
            k += 24;
    } else
        k = 0;

    if (ps[screenpeek].ftq == 115 || ps[screenpeek].ftq == 116) {
        /* Important messages sit above the last active chat line. */
        k = quotebot;
        for (i = 0; i < MAXUSERQUOTES; i++) {
            if (lifetime[i] <= 0)
                break;
            k -= 8;
        }
        k -= 4;
    }

    j = ps[screenpeek].fta;
    if (j > 4)
        game_text(320 >> 1, k, fta_quotes[ps[screenpeek].ftq], 0, 2 + 8 + 16);
    else if (j > 2)
        game_text(320 >> 1, k, fta_quotes[ps[screenpeek].ftq], 0, 2 + 8 + 16 + 1);
    else
        game_text(320 >> 1, k, fta_quotes[ps[screenpeek].ftq], 0, 2 + 8 + 16 + 1 + 32);
}

void FTA(short q, struct Player *p)
{
    if (fta_on == 1) {
        if (p->fta > 0 && q != 115 && q != 116)
            if (p->ftq == 115 || p->ftq == 116)
                return;

        p->fta = 100;

        if (p->ftq != q || q == 26) {
            p->ftq = q;
            text_changed = NUMPAGES;
            status_changed = NUMPAGES;
        }
    }
}

extern unsigned char palette[];
extern void setview(long, long, long, long);
extern void flushperms(void);
extern void palto(char, char, char, long);
extern void KB_FlushKeyboardQueue(void);
extern void clearview(long);
extern void nextpage(void);
extern volatile unsigned long totalclock;
extern long KB_KeyWaiting(void);
extern void getpackets(void);

/* EPB keeps one full-screen tile. The key and timeout exits share
 * the last four restores and return in operatefta. */
void showtwoscreens(void)
{
    short i;
    setview(0, 0, xdim - 1, ydim - 1);
    flushperms();
    ps[myconnectindex].palette = palette;
    for (i = 0; i < 64; i += 7)
        palto(0, 0, 0, i);
    KB_FlushKeyboardQueue();
    clearview(0L);
    draw_hud_sprite(0, 0, 65536L, 0, 2500, 0, 0, 2 + 8 + 16 + 64, 0, 0, xdim - 1, ydim - 1);
    nextpage();
    for (i = 63; i > 0; i -= 7)
        palto(0, 0, 0, i);
    totalclock = 0;
    while (!KB_KeyWaiting() && (long)totalclock < 2400)
        getpackets();
}

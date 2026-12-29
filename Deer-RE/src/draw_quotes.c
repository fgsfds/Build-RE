/*
 * Adapted from NBlood/Redneck-Rampage-RE game2.c, helpers.
 * Copyright (C) 1996, 2003 - 3D Realms Entertainment
 * Copyright (C) 2017-2019 Nuke.YKT
 * Original source: 1996 - Todd Replogle.
 * Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms.
 *
 * This file is free software under the GNU General Public License,
 * version 2 or (at your option) any later version.
 * Distributed without any warranty, including MERCHANTABILITY or FITNESS
 * FOR A PARTICULAR PURPOSE. See GPL-2.0.TXT for the license.
 *
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/game2.c
 */
#include "USERDEFS.H"
#include "PLAYER.H"

extern unsigned char redraw_page, redraw_status;
extern short user_quote_time, view_player, connecthead, connectpoint2[16];
extern char *user_quote;
extern char quote_text[192][64];

int draw_text(int, int, char *, char);
#pragma aux draw_text modify exact [eax ebx ecx edx]

void draw_quotes(void)
{
    short remaining, player, y;

    if (user_quote_time > 0) {
        if (ud.screen_size > 0)
            draw_text(160, 159, user_quote, 0);
        else
            draw_text(160, 192, user_quote, 0);
        if (user_quote_time == 1) {
            redraw_page = 1;
            redraw_status = 1;
        }
    }
    remaining = players[view_player].fta;
    if (remaining > 1) {
        if (ud.coop != 1 && ud.screen_size > 0 && ud.multimode > 1) {
            /* The highest connected slot sets the height of the score area. */
            short highest = 0;
            y = 8;
            for (player = connecthead; player >= 0; player = connectpoint2[player])
                if (player > highest)
                    highest = player;
            if (highest >= 4 && highest <= 8)
                y += 8;
            else if (highest > 8 && highest <= 12)
                y += 16;
            else if (highest > 12)
                y += 24;
        } else {
            y = 0;
        }
        draw_text(160, y, quote_text[players[view_player].ftq], 0);
    }
}

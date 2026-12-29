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

void set_player_quote(short quote, struct player_record *player)
{
    if (ud.fta_on == 1) {
        /* Only quotes 115 and 116 can replace either one while active. */
        if (player->fta > 0 && quote != 115 && quote != 116)
            if (player->ftq == 115 || player->ftq == 116)
                return;
        player->fta = 100;
        if (player->ftq != quote) {
            redraw_page = 1;
            redraw_status = 1;
            player->ftq = quote;
        }
    }
}

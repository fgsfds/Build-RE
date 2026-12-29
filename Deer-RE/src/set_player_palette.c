/*
 * Adapted from NBlood/Redneck-Rampage-RE player1.c, Deer palette selection.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/player1.c
 */

#include "PLAYER.H"

extern char default_palette[768];
extern char restorepalette;
extern char palette_notice[];
void print_notice(const char *);
#pragma aux print_notice modify exact [eax]

void set_player_palette(struct player_record *p)
{
    if (default_palette) {
        p->palette = default_palette;
        restorepalette = 1;
    } else
        print_notice(palette_notice);
}

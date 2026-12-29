/*
 * Adapted from NBlood/Redneck-Rampage-RE premap.c and DUKE3D.H, player and level helpers.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/premap.c
 */
#include "USERDEFS.H"
#include "PLAYER.H"
#include "LEVEL.H"

/* The original reads the player count and local index as a single dword.
 * The high word is the signed myconnectindex. Both links check adjacency. */
extern int packed_player;
extern char palette[768];
void palette_fade(char, char, char, long);
#pragma aux palette_fade modify exact [eax ebx ecx edx]
void resize_view(void);
#pragma aux resize_view modify exact [eax]
void clearview(long);
#pragma aux clearview modify exact [eax]
void draw_menu_background(void);
#pragma aux draw_menu_background modify exact [eax]
int menu_text(int, int, short, short, char *);
#pragma aux menu_text modify exact [eax ebx ecx edx]
void nextpage(void);
#pragma aux nextpage modify exact [eax ebx ecx edx]
void KB_FlushKeyboardQueue(void);
#pragma aux KB_FlushKeyboardQueue modify exact [eax]

void show_front_screens(void)
{
    int old_size, fade;

    if (ud.recstat != 2) {
        players[packed_player >> 16].palette = palette;
        for (fade = 0; fade < 63; fade += 7)
            palette_fade(0, 0, 0, fade);

        old_size = ud.screen_size;
        ud.screen_size = 0;
        resize_view();
        clearview(0);
        draw_menu_background();

        if (board_filename[0] && ud.level_number == 7 && ud.volume_number == 0) {
            menu_text(160, 140, 0, 0, user_map_text);
            menu_text(160, 160, 0, 0, board_filename);
        } else if (lastlevel) {
            menu_text(160, 140, 0, 0, last_level_text);
            menu_text(160, 164, 0, 0, last_level_name);
        } else {
            menu_text(160, 140, 0, 0, entering_text);
            menu_text(160, 164, 0, 0, level_names[ud.volume_number * 7 + ud.level_number]);
        }
        nextpage();
        for (fade = 63; fade > 0; fade -= 7)
            palette_fade(0, 0, 0, fade);
        KB_FlushKeyboardQueue();
        ud.screen_size = old_size;
    } else {
        clearview(0);
        players[packed_player >> 16].palette = palette;
        palette_fade(0, 0, 0, 0);
        draw_menu_background();
        menu_text(160, 155, 0, 0, loading_text);
        nextpage();
    }
}

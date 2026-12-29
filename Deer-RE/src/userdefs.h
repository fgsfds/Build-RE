/*
 * Adapted from NBlood/Redneck-Rampage-RE player3.c and player4.c, Deer player settings.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/player3.c
 */
#ifndef DEER_USER_DEFS_H
#define DEER_USER_DEFS_H

/* Packed at 0xbf570 in the third LE object. The setup code starts
 * its string and display preferences at pwlockout, 0x484 bytes in. */
struct user_defs {
    char god, warp_on, cashman, eog, showallmap;
    char show_help, scrollmode, clipping;
    char user_name[16][32];
    char user_pals[16];
    char ridecule[10][40];
    char savegame[10][22];
    char pwlockout[128], rtsname[128];
    char overhead_on, last_overhead, showweapons;

    short pause_on, from_bonus;
    short camerasprite, last_camsprite;
    short last_level, secretlevel;

    long const_visibility, uw_framerate;
    long camera_time, folfvel, folavel, folx, foly, fola;
    long reccnt;

    int entered_name, screen_tilting, shadows, fta_on, executions, auto_run;
    int coords, tickrate, m_coop, coop, screen_size, lockout, crosshair;
    int wchoice[16][17], playerai;

    int respawn_monsters, respawn_items, respawn_inventory, recstat, monsters_off, brightness;
    int m_respawn_items, m_respawn_monsters, m_respawn_inventory, m_recstat, m_monsters_off,
        detail;
    int m_ffire, ffire, m_player_skill, m_level_number, m_volume_number, multimode;
    int player_skill, level_number, volume_number, m_marker, marker, mouseflip;
};
extern struct user_defs ud;

#define USER_OFFSET(field) ((unsigned)&(((struct user_defs *)0)->field))
typedef char user_size_check[sizeof(struct user_defs) == 0xa8f ? 1 : -1];
typedef char user_scroll_check[USER_OFFSET(scrollmode) == 6 ? 1 : -1];
typedef char user_camera_check[USER_OFFSET(camerasprite) == 0x58b ? 1 : -1];
typedef char user_coop_check[USER_OFFSET(coop) == 0x5db ? 1 : -1];
typedef char user_filter_check[USER_OFFSET(lockout) == 0x5e3 ? 1 : -1];
typedef char user_multimode_check[USER_OFFSET(multimode) == 0xa73 ? 1 : -1];
typedef char user_lock_check[USER_OFFSET(pwlockout) == 0x484 ? 1 : -1];
typedef char user_pause_check[USER_OFFSET(pause_on) == 0x587 ? 1 : -1];
typedef char user_quotes_check[USER_OFFSET(fta_on) == 0x5c3 ? 1 : -1];
typedef char user_run_check[USER_OFFSET(auto_run) == 0x5cb ? 1 : -1];
typedef char user_recstat_check[USER_OFFSET(recstat) == 0xa3b ? 1 : -1];
typedef char user_screen_check[USER_OFFSET(screen_size) == 0x5df ? 1 : -1];
typedef char user_choices_check[USER_OFFSET(wchoice) == 0x5eb ? 1 : -1];
typedef char user_marker_check[USER_OFFSET(m_marker) == 0xa83 ? 1 : -1];
typedef char user_flip_check[USER_OFFSET(mouseflip) == 0xa8b ? 1 : -1];
#undef USER_OFFSET

#endif

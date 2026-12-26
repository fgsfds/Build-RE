/*
 * Adapted from NBlood/Redneck-Rampage-RE player3.c and player4.c, Deer input and settings.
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
#ifndef DEER_PLAYER_INPUT_H
#define DEER_PLAYER_INPUT_H

#include "MOTION.H"

#include "PACKET.H"

extern struct input loc, sync[16], input_fifo[256][16];
extern long vel, svel, angvel, horiz;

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

#define INPUT_OFFSET(record, field) ((unsigned)&(((struct record *)0)->field))
typedef char input_access_check[INPUT_OFFSET(player_record, access_incs) == 0x2e2 ? 1 : -1];
typedef char input_active_check[INPUT_OFFSET(player_record, active_input) == 0x60f ? 1 : -1];
typedef char input_pause_check[INPUT_OFFSET(user_defs, pause_on) == 0x587 ? 1 : -1];
typedef char input_run_check[INPUT_OFFSET(user_defs, auto_run) == 0x5cb ? 1 : -1];
typedef char input_flip_check[INPUT_OFFSET(user_defs, mouseflip) == 0xa8b ? 1 : -1];
#undef INPUT_OFFSET

#endif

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
#include "USERDEFS.H"

extern struct input loc, sync[16], input_fifo[256][16];
extern long vel, svel, angvel, horiz;

#define INPUT_OFFSET(record, field) ((unsigned)&(((struct record *)0)->field))
typedef char input_access_check[INPUT_OFFSET(player_record, access_incs) == 0x2e2 ? 1 : -1];
typedef char input_active_check[INPUT_OFFSET(player_record, active_input) == 0x60f ? 1 : -1];
#undef INPUT_OFFSET

#endif

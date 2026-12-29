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
#ifndef DEER_INPUT_PACKET_H
#define DEER_INPUT_PACKET_H

/* The input FIFO, network and demo streams use the same packed ten bytes. */
struct input {
    signed char avel, horz;
    short fvel, svel;
    unsigned long bits;
};
typedef char input_size_check[sizeof(struct input) == 10 ? 1 : -1];

#endif

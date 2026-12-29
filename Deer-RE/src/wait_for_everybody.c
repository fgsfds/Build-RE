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
/* Both normal exits use the return at the end of cache_sprite_tiles.
 * Keep the intervening level routines in their original compile order. */
#include "CACHESPR.C"
#include "CACHEGUD.C"
#include "LVLSETUP.C"
#include "NEWGAME.C"
#include "RESETSPR.C"
#include "FRAGCLR.C"
#include "TIMEREST.C"
#include "REMAPS.C"

extern unsigned char player_ready[16];
extern unsigned char packbuf[576];
extern volatile char escape_pressed;
extern char waitabort;

void send_packet(int, unsigned char *, int);
#pragma aux send_packet modify exact [eax ebx edx]
void get_packets(void);
#pragma aux get_packets modify exact [eax]

void wait_for_everybody(void)
{
    long i;

    if (numplayers < 2)
        return;
    waitabort = 0;
    packbuf[0] = 250;
    for (i = connecthead; i >= 0; i = connectpoint2[i])
        if (i != myconnectindex)
            send_packet(i, packbuf, 1);

    player_ready[myconnectindex]++;
    do {
        if (escape_pressed) {
            waitabort = 1;
            return;
        }
        get_packets();
        for (i = connecthead; i >= 0; i = connectpoint2[i])
            if (player_ready[i] < player_ready[myconnectindex])
                break;
    } while (i >= 0);
}

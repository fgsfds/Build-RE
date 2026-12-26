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
/* The packed aliases start two bytes before their signed player indices.
 * Preserve the original 32-bit loads and high-word shifts. */
extern int packed_head, packed_player;
extern char packed_next[];
extern short connectpoint2[16];
extern unsigned char tempbuf[2048];
extern volatile int checksume, totalclock;

void send_packet(int, void *, int);
#pragma aux send_packet parm [eax] [edx] [ebx] modify exact [eax ebx edx]
void get_packets(void);
#pragma aux get_packets modify exact [eax]

char network_checksum(int sum)
{
    int peer, next_poll;
    next_poll = totalclock;
    /* Packet 9 carries a 31-bit checksum, least significant byte first. */
    tempbuf[0] = 9;
    tempbuf[1] = sum & 255;
    tempbuf[2] = (sum & 0xff00) >> 8;
    tempbuf[3] = (sum & 0xff0000) >> 16;
    tempbuf[4] = (sum & 0x7f000000) >> 24;
    if (connectpoint2[packed_player >> 16] < 0)
        peer = packed_head >> 16;
    else
        peer = *(int *)(packed_next + (packed_player >> 16) * 2) >> 16;
    send_packet(peer, tempbuf, 5);
    checksume = -1;
    while (checksume == -1)
        if (totalclock >= next_poll) {
            get_packets();
            next_poll = totalclock + 8;
        }
    return sum != checksume;
}

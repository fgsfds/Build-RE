/*
 * Adapted from NBlood/Redneck-Rampage-RE game1.c, packet handling.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/game1.c
 */
extern char ready2send;
extern volatile int totalclock;
extern volatile char escape_pressed;
extern short connecthead, connect_next[16], local_player;
extern unsigned char packet_buffer[576];
void get_packets(void);
#pragma aux get_packets modify exact [eax]
void send_packet(int, unsigned char *, int);
#pragma aux send_packet modify exact [eax ebx edx]

/* The receiver and the input timer both jump to this routine's return. */
int local_ax(int);
#pragma aux local_ax = parm nomemory [eax] value [eax] modify exact [];

void quit_wait(void)
{
    long i, j, oldtotalclock;
    ready2send = 0;
    for (j = 0; j < 8; j++) {
        oldtotalclock = totalclock;
        while (totalclock < oldtotalclock + 4)
            get_packets();
        if (escape_pressed)
            return;
        packet_buffer[0] = 127;
        for (i = connecthead; i >= 0; i = connect_next[i])
            if (i != local_ax(local_player))
                send_packet(i, packet_buffer, 1);
    }
}

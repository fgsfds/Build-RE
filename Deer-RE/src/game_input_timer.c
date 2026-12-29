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

int klabs(int);
#pragma aux klabs = "test eax,eax" "jns absolute_done" "neg eax" "absolute_done:" parm nomemory [eax] value [eax] modify exact [eax];
int ksgn(int);
#pragma aux ksgn = "add ebx,ebx" "sbb eax,eax" "cmp eax,ebx" "adc al,0" parm nomemory [ebx] value [eax] modify exact [eax ebx];

/* Keep the original order for Watcom's shared returns. The packet
 * receiver also provides the input layout and the Build copy helper. */
#include "PACKETS.C"

typedef struct input input;
extern int ototalclock, avgfvel, avgsvel, avgavel, avghorz;
extern unsigned avgbits;
extern char networkmode;
extern int myminlag[16], mymaxlag, bufferjitter, syncvaltail;
extern input loc;

struct player_timer {
    int OnMotorcycle;
    char gap[32];
    int OnBoat;
    char tail[0x623 - 40];
};
extern struct player_timer ps[16];
#define TICSPERFRAME 4
#define MOVEFIFOSIZ 256
#define TIMERUPDATESIZ 32
#define min(a, b) ((a) < (b) ? (a) : (b))
#define max(a, b) ((a) > (b) ? (a) : (b))

int getoutputcirclesize(void);
#pragma aux getoutputcirclesize modify exact [eax]
void getinput(int);
#pragma aux getinput modify exact [eax]
void getinputmotorcycle(int);
#pragma aux getinputmotorcycle modify exact [eax]
void getinputboat(int);
#pragma aux getinputboat modify exact [eax]
void computergetinput(int, input *);
#pragma aux computergetinput modify exact [eax]

/* Average local input, update lag and jitter, then send delta packets.
 * All nine early returns share the quit_wait epilogue at 0x11fa5. */
void game_input_timer(void)
{
    long i, j, k, l;
    input *osyn, *nsyn;

    if ((totalclock < ototalclock + TICSPERFRAME) || (ready2send == 0))
        return;
    ototalclock += TICSPERFRAME;

    get_packets();
    if (getoutputcirclesize() >= 16)
        return;

    for (i = connecthead; i >= 0; i = connect_next[i])
        if (i != local_player)
            if (move_fifo_end[i] < move_fifo_end[local_player] - 200)
                return;

    if (ps[local_player].OnMotorcycle)
        getinputmotorcycle(local_player);
    else if (ps[local_player].OnBoat)
        getinputboat(local_player);
    else

        getinput(local_player);

    avgfvel += loc.fvel;
    avgsvel += loc.svel;
    avgavel += loc.avel;
    avghorz += loc.horz;
    avgbits |= loc.bits;
    if (move_fifo_end[local_player] & (moves_per_packet - 1)) {
        copybufbyte(
            &input_fifo[(move_fifo_end[local_player] - 1) & (MOVEFIFOSIZ - 1)][local_player],
            &input_fifo[move_fifo_end[local_player] & (MOVEFIFOSIZ - 1)][local_player],
            sizeof(input));
        move_fifo_end[local_player]++;
        return;
    }
    nsyn = &input_fifo[move_fifo_end[local_player] & (MOVEFIFOSIZ - 1)][local_player];
    nsyn[0].fvel = avgfvel / moves_per_packet;
    nsyn[0].svel = avgsvel / moves_per_packet;
    nsyn[0].avel = avgavel / moves_per_packet;
    nsyn[0].horz = avghorz / moves_per_packet;
    nsyn[0].bits = avgbits;
    avgfvel = avgsvel = avgavel = avghorz = avgbits = 0;
    move_fifo_end[local_player]++;

    if (numplayers < 2) {
        if (ud.multimode > 1)
            for (i = connecthead; i >= 0; i = connect_next[i])
                if (i != local_player) {
                    if (ud.playerai)
                        computergetinput(i,
                                         &input_fifo[move_fifo_end[i] & (MOVEFIFOSIZ - 1)][i]);
                    move_fifo_end[i]++;
                }
        return;
    }

    for (i = connecthead; i >= 0; i = connect_next[i])
        if (i != local_player) {
            k = (move_fifo_end[local_player] - 1) - move_fifo_end[i];
            myminlag[i] = min(myminlag[i], k);
            mymaxlag = max(mymaxlag, k);
        }

    if (((move_fifo_end[local_player] - 1) & (TIMERUPDATESIZ - 1)) == 0) {
        i = mymaxlag - bufferjitter;
        mymaxlag = 0;
        if (i > 0)
            bufferjitter += ((3 + i) >> 2);
        else if (i < 0)
            bufferjitter -= ((1 - i) >> 2);
    }

    if (networkmode == 1) {
        packet_buffer[0] = 17;
        if ((move_fifo_end[local_player] - 1) == 0)
            packet_buffer[0] = 16;
        j = 1;

        /* Update timing and buffer jitter. */
        if (((move_fifo_end[local_player] - 1) & (TIMERUPDATESIZ - 1)) == 0) {
            if (local_player != connecthead) {
                i = myminlag[connecthead] - other_min_lag;
                if (klabs(i) > 8)
                    i >>= 1;
                else if (klabs(i) > 2)
                    i = ksgn(i);
                else
                    i = 0;

                totalclock -= TICSPERFRAME * i;
                myminlag[connecthead] -= i;
                other_min_lag += i;
            }

            if (local_player == connecthead)
                for (i = connect_next[connecthead]; i >= 0; i = connect_next[i])
                    packet_buffer[j++] = min(max(myminlag[i], -128), 127);

            for (i = connecthead; i >= 0; i = connect_next[i])
                myminlag[i] = 0x7fffffff;
        }

        osyn = (input *)&input_fifo[(move_fifo_end[local_player] - 2) & (MOVEFIFOSIZ - 1)]
                                   [local_player];
        nsyn = (input *)&input_fifo[(move_fifo_end[local_player] - 1) & (MOVEFIFOSIZ - 1)]
                                   [local_player];

        k = j;
        packet_buffer[j++] = 0;

        if (nsyn[0].fvel != osyn[0].fvel) {
            packet_buffer[j++] = (char)nsyn[0].fvel;
            packet_buffer[j++] = (char)(nsyn[0].fvel >> 8);
            packet_buffer[k] |= 1;
        }
        if (nsyn[0].svel != osyn[0].svel) {
            packet_buffer[j++] = (char)nsyn[0].svel;
            packet_buffer[j++] = (char)(nsyn[0].svel >> 8);
            packet_buffer[k] |= 2;
        }
        if (nsyn[0].avel != osyn[0].avel) {
            packet_buffer[j++] = (signed char)nsyn[0].avel;
            packet_buffer[k] |= 4;
        }
        if ((nsyn[0].bits ^ osyn[0].bits) & 0x000000ff)
            packet_buffer[j++] = (nsyn[0].bits & 255), packet_buffer[k] |= 8;
        if ((nsyn[0].bits ^ osyn[0].bits) & 0x0000ff00)
            packet_buffer[j++] = ((nsyn[0].bits >> 8) & 255), packet_buffer[k] |= 16;
        if ((nsyn[0].bits ^ osyn[0].bits) & 0x00ff0000)
            packet_buffer[j++] = ((nsyn[0].bits >> 16) & 255), packet_buffer[k] |= 32;
        if ((nsyn[0].bits ^ osyn[0].bits) & 0xff000000)
            packet_buffer[j++] = ((nsyn[0].bits >> 24) & 255), packet_buffer[k] |= 64;
        if (nsyn[0].horz != osyn[0].horz) {
            packet_buffer[j++] = (char)nsyn[0].horz;
            packet_buffer[k] |= 128;
        }

        while (sync_head[local_player] != syncvaltail) {
            packet_buffer[j++] = sync_values[local_player][syncvaltail & (MOVEFIFOSIZ - 1)];
            syncvaltail++;
        }

        for (i = connecthead; i >= 0; i = connect_next[i])
            if (i != local_player)
                send_packet(i, packet_buffer, j);

        return;
    }
    if (local_player != connecthead) /* Client */
    {
        /* Update timing and buffer jitter. */
        if (((move_fifo_end[local_player] - 1) & (TIMERUPDATESIZ - 1)) == 0) {
            i = myminlag[connecthead] - other_min_lag;
            if (klabs(i) > 8)
                i >>= 1;
            else if (klabs(i) > 2)
                i = ksgn(i);
            else
                i = 0;

            totalclock -= TICSPERFRAME * i;
            myminlag[connecthead] -= i;
            other_min_lag += i;

            for (i = connecthead; i >= 0; i = connect_next[i])
                myminlag[i] = 0x7fffffff;
        }

        packet_buffer[0] = 1;
        packet_buffer[1] = 0;
        j = 2;

        osyn = (input *)&input_fifo[(move_fifo_end[local_player] - 2) & (MOVEFIFOSIZ - 1)]
                                   [local_player];
        nsyn = (input *)&input_fifo[(move_fifo_end[local_player] - 1) & (MOVEFIFOSIZ - 1)]
                                   [local_player];

        if (nsyn[0].fvel != osyn[0].fvel) {
            packet_buffer[j++] = (char)nsyn[0].fvel;
            packet_buffer[j++] = (char)(nsyn[0].fvel >> 8);
            packet_buffer[1] |= 1;
        }
        if (nsyn[0].svel != osyn[0].svel) {
            packet_buffer[j++] = (char)nsyn[0].svel;
            packet_buffer[j++] = (char)(nsyn[0].svel >> 8);
            packet_buffer[1] |= 2;
        }
        if (nsyn[0].avel != osyn[0].avel) {
            packet_buffer[j++] = (signed char)nsyn[0].avel;
            packet_buffer[1] |= 4;
        }
        if ((nsyn[0].bits ^ osyn[0].bits) & 0x000000ff)
            packet_buffer[j++] = (nsyn[0].bits & 255), packet_buffer[1] |= 8;
        if ((nsyn[0].bits ^ osyn[0].bits) & 0x0000ff00)
            packet_buffer[j++] = ((nsyn[0].bits >> 8) & 255), packet_buffer[1] |= 16;
        if ((nsyn[0].bits ^ osyn[0].bits) & 0x00ff0000)
            packet_buffer[j++] = ((nsyn[0].bits >> 16) & 255), packet_buffer[1] |= 32;
        if ((nsyn[0].bits ^ osyn[0].bits) & 0xff000000)
            packet_buffer[j++] = ((nsyn[0].bits >> 24) & 255), packet_buffer[1] |= 64;
        if (nsyn[0].horz != osyn[0].horz) {
            packet_buffer[j++] = (char)nsyn[0].horz;
            packet_buffer[1] |= 128;
        }

        while (sync_head[local_player] != syncvaltail) {
            packet_buffer[j++] = sync_values[local_player][syncvaltail & (MOVEFIFOSIZ - 1)];
            syncvaltail++;
        }

        send_packet(connecthead, packet_buffer, j);
        return;
    }

    /* Keep the saved input available for a retransmission. */
    for (i = connecthead; i >= 0; i = connect_next[i])
        if (move_fifo_end[i] <= move_fifo_send_plc) {
            packet_buffer[0] = 127;
            for (i = connect_next[connecthead]; i >= 0; i = connect_next[i])
                send_packet(i, packet_buffer, 1);
            return;
        }

    while (1) /* Master */
    {
        for (i = connecthead; i >= 0; i = connect_next[i])
            if (player_quit[i] && (move_fifo_end[i] <= move_fifo_send_plc))
                return;

        osyn = (input *)&input_fifo[(move_fifo_send_plc - 1) & (MOVEFIFOSIZ - 1)][0];
        nsyn = (input *)&input_fifo[(move_fifo_send_plc) & (MOVEFIFOSIZ - 1)][0];

        /* Broadcast the master packet. */
        packet_buffer[0] = 0;
        j = 1;

        /* Update timing and buffer jitter. */
        if ((move_fifo_send_plc & (TIMERUPDATESIZ - 1)) == 0) {
            for (i = connect_next[connecthead]; i >= 0; i = connect_next[i])
                if (player_quit[i])
                    packet_buffer[j++] = min(max(myminlag[i], -128), 127);

            for (i = connecthead; i >= 0; i = connect_next[i])
                myminlag[i] = 0x7fffffff;
        }

        k = j;
        for (i = connecthead; i >= 0; i = connect_next[i])
            j += player_quit[i];
        for (i = connecthead; i >= 0; i = connect_next[i]) {
            if (player_quit[i] == 0)
                continue;

            packet_buffer[k] = 0;
            if (nsyn[i].fvel != osyn[i].fvel) {
                packet_buffer[j++] = (char)nsyn[i].fvel;
                packet_buffer[j++] = (char)(nsyn[i].fvel >> 8);
                packet_buffer[k] |= 1;
            }
            if (nsyn[i].svel != osyn[i].svel) {
                packet_buffer[j++] = (char)nsyn[i].svel;
                packet_buffer[j++] = (char)(nsyn[i].svel >> 8);
                packet_buffer[k] |= 2;
            }
            if (nsyn[i].avel != osyn[i].avel) {
                packet_buffer[j++] = (signed char)nsyn[i].avel;
                packet_buffer[k] |= 4;
            }
            if ((nsyn[i].bits ^ osyn[i].bits) & 0x000000ff)
                packet_buffer[j++] = (nsyn[i].bits & 255), packet_buffer[k] |= 8;
            if ((nsyn[i].bits ^ osyn[i].bits) & 0x0000ff00)
                packet_buffer[j++] = ((nsyn[i].bits >> 8) & 255), packet_buffer[k] |= 16;
            if ((nsyn[i].bits ^ osyn[i].bits) & 0x00ff0000)
                packet_buffer[j++] = ((nsyn[i].bits >> 16) & 255), packet_buffer[k] |= 32;
            if ((nsyn[i].bits ^ osyn[i].bits) & 0xff000000)
                packet_buffer[j++] = ((nsyn[i].bits >> 24) & 255), packet_buffer[k] |= 64;
            if (nsyn[i].horz != osyn[i].horz) {
                packet_buffer[j++] = (char)nsyn[i].horz;
                packet_buffer[k] |= 128;
            }
            k++;
        }

        while (sync_head[local_player] != syncvaltail) {
            packet_buffer[j++] = sync_values[local_player][syncvaltail & (MOVEFIFOSIZ - 1)];
            syncvaltail++;
        }

        for (i = connect_next[connecthead]; i >= 0; i = connect_next[i])
            if (player_quit[i]) {
                send_packet(i, packet_buffer, j);
                if (nsyn[i].bits & (1 << 26))
                    player_quit[i] = 0;
            }

        move_fifo_send_plc += moves_per_packet;
    }
}

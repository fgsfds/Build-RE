//-------------------------------------------------------------------------
/*
Copyright (C) 1996, 2003 - 3D Realms Entertainment
Copyright (C) 2000, 2003 - Matt Saettler (EDuke Enhancements)

This file is part of Enhanced Duke Nukem 3D version 1.5 - Atomic Edition

Duke Nukem 3D is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License
as published by the Free Software Foundation; either version 2
of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.

Original Source: 1996 - Todd Replogle
Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms

EDuke enhancements integrated: 04/13/2003 - Matt Saettler

Note: EDuke source was in transition.  Changes are in-progress in the
source as it is released.

*/

/* EPB collects one ten-byte input per local tick. The packet
 * interval is a positive power of two. Lag correction runs every
 * 32 frames. The master waits until all active players have input. */
#include "gamepack.h"
#include "actabs.h"
#include "actsign.h"

#define TICSPERFRAME 4
#define min(x, y) (((x) < (y)) ? (x) : (y))
#define max(x, y) (((x) > (y)) ? (x) : (y))
extern long myminlag[], mymaxlag, bufferjitter, playerai;
extern long ototalclock, avgfvel, avgsvel, avgavel, avghorz, avgbits;
extern volatile long totalclock;
extern char ready2send, networkmode;
extern input loc;
extern unsigned long syncvaltail;
extern void getpackets(void), getinput(short), computergetinput(long, input *);
extern int getoutputcirclesize(void);
extern void sendpacket(long, char *, long);

void faketimerhandler(void)
{
    long i, j, k, l;
    input *osyn, *nsyn;

    if (qe == 0 && left_control && left_alt && delete_pressed) {
        qe = 1;
        gameexit(quick_exit);
    }
    if ((totalclock < (long)(ototalclock + (unsigned long)TICSPERFRAME)) || (ready2send == 0))
        return;
    ototalclock += (unsigned long)TICSPERFRAME;
    getpackets();
    if (getoutputcirclesize() >= 16)
        return;
    for (i = connecthead; i >= 0; i = connectpoint2[i])
        if (i != myconnectindex)
            if (movefifoend[i] < DIFF(movefifoend[myconnectindex], 200))
                return;

    getinput(myconnectindex);
    avgfvel += loc.fvel;
    avgsvel += loc.svel;
    avgavel += loc.avel;
    avghorz += loc.horz;
    avgbits |= loc.bits;

    if (movefifoend[myconnectindex] & (movesperpacket - 1)) {
        copybufbyte(
            &inputfifo[(movefifoend[myconnectindex] - 1u) & (MOVEFIFOSIZ - 1)][myconnectindex],
            &inputfifo[movefifoend[myconnectindex] & (MOVEFIFOSIZ - 1)][myconnectindex],
            sizeof(input));
        movefifoend[myconnectindex] += 1u;
        return;
    }
    nsyn = &inputfifo[movefifoend[myconnectindex] & (MOVEFIFOSIZ - 1)][myconnectindex];
    nsyn[0].fvel = avgfvel / movesperpacket;
    nsyn[0].svel = avgsvel / movesperpacket;
    nsyn[0].avel = avgavel / movesperpacket;
    nsyn[0].horz = avghorz / movesperpacket;
    nsyn[0].bits = avgbits;
    avgfvel = avgsvel = avgavel = avghorz = avgbits = 0;
    movefifoend[myconnectindex] += 1u;

    if (numplayers < 2) {
        if (multimode > 1)
            for (i = connecthead; i >= 0; i = connectpoint2[i])
                if (i != myconnectindex) {
                    if (playerai)
                        computergetinput(i, &inputfifo[movefifoend[i] & (MOVEFIFOSIZ - 1)][i]);
                    movefifoend[i] += 1u;
                }
        return;
    }
    for (i = connecthead; i >= 0; i = connectpoint2[i])
        if (i != myconnectindex) {
            k = DIFF(movefifoend[myconnectindex] - 1u, movefifoend[i]);
            myminlag[i] = min(myminlag[i], k);
            mymaxlag = max(mymaxlag, k);
        }
    if (((movefifoend[myconnectindex] - 1u) & (TIMERUPDATESIZ - 1)) == 0) {
        i = DIFF(mymaxlag, bufferjitter);
        mymaxlag = 0;
        if (i > 0)
            bufferjitter += (unsigned long)((long)(3u + i) >> 2);
        else if (i < 0)
            bufferjitter -= (unsigned long)(DIFF(1, i) >> 2);
    }

    /* Peer mode sends a copy to each other player. */
    if (networkmode == 1) {
        packbuf[0] = 17;
        if ((movefifoend[myconnectindex] - 1u) == 0)
            packbuf[0] = 16;
        j = 1;
        if (((movefifoend[myconnectindex] - 1u) & (TIMERUPDATESIZ - 1)) == 0) {
            if (myconnectindex != connecthead) {
                i = DIFF(myminlag[connecthead], otherminlag);
                if (klabs(i) > 8)
                    i >>= 1;
                else if (klabs(i) > 2)
                    i = ksgn(i);
                else
                    i = 0;
                totalclock -= TICSPERFRAME * (unsigned long)i;
                myminlag[connecthead] -= (unsigned long)i;
                otherminlag += (unsigned long)i;
            }
            if (myconnectindex == connecthead)
                for (i = connectpoint2[connecthead]; i >= 0; i = connectpoint2[i])
                    packbuf[j++] = min(max(myminlag[i], -128), 127);
            for (i = connecthead; i >= 0; i = connectpoint2[i])
                myminlag[i] = 0x7fffffff;
        }
        osyn = &inputfifo[(movefifoend[myconnectindex] - 2u) & (MOVEFIFOSIZ - 1)][myconnectindex];
        nsyn = &inputfifo[(movefifoend[myconnectindex] - 1u) & (MOVEFIFOSIZ - 1)][myconnectindex];
        k = j;
        packbuf[j++] = 0;
        if (nsyn[0].fvel != osyn[0].fvel) {
            packbuf[j++] = (char)nsyn[0].fvel;
            packbuf[j++] = (char)(nsyn[0].fvel >> 8);
            packbuf[k] |= 1;
        }
        if (nsyn[0].svel != osyn[0].svel) {
            packbuf[j++] = (char)nsyn[0].svel;
            packbuf[j++] = (char)(nsyn[0].svel >> 8);
            packbuf[k] |= 2;
        }
        if (nsyn[0].avel != osyn[0].avel) {
            packbuf[j++] = (signed char)nsyn[0].avel;
            packbuf[k] |= 4;
        }
        if ((nsyn[0].bits ^ osyn[0].bits) & 0x000000ff)
            packbuf[j++] = (nsyn[0].bits & 255), packbuf[k] |= 8;
        if ((nsyn[0].bits ^ osyn[0].bits) & 0x0000ff00)
            packbuf[j++] = ((nsyn[0].bits >> 8) & 255), packbuf[k] |= 16;
        if ((nsyn[0].bits ^ osyn[0].bits) & 0x00ff0000)
            packbuf[j++] = ((nsyn[0].bits >> 16) & 255), packbuf[k] |= 32;
        if ((nsyn[0].bits ^ osyn[0].bits) & 0xff000000)
            packbuf[j++] = ((nsyn[0].bits >> 24) & 255), packbuf[k] |= 64;
        if (nsyn[0].horz != osyn[0].horz) {
            packbuf[j++] = (char)nsyn[0].horz;
            packbuf[k] |= 128;
        }
        while (syncvalhead[myconnectindex] != syncvaltail) {
            packbuf[j++] = syncval[myconnectindex][syncvaltail & (MOVEFIFOSIZ - 1)];
            syncvaltail++;
        }
        for (i = connecthead; i >= 0; i = connectpoint2[i])
            if (i != myconnectindex)
                sendpacket(i, (char *)packbuf, j);
        return;
    }

    /* In master mode a client sends its changes only to the host. */
    if (myconnectindex != connecthead) {
        if (((movefifoend[myconnectindex] - 1u) & (TIMERUPDATESIZ - 1)) == 0) {
            i = DIFF(myminlag[connecthead], otherminlag);
            if (klabs(i) > 8)
                i >>= 1;
            else if (klabs(i) > 2)
                i = ksgn(i);
            else
                i = 0;
            totalclock -= TICSPERFRAME * (unsigned long)i;
            myminlag[connecthead] -= (unsigned long)i;
            otherminlag += (unsigned long)i;
            for (i = connecthead; i >= 0; i = connectpoint2[i])
                myminlag[i] = 0x7fffffff;
        }
        packbuf[0] = 1;
        packbuf[1] = 0;
        j = 2;
        osyn = &inputfifo[(movefifoend[myconnectindex] - 2u) & (MOVEFIFOSIZ - 1)][myconnectindex];
        nsyn = &inputfifo[(movefifoend[myconnectindex] - 1u) & (MOVEFIFOSIZ - 1)][myconnectindex];
        if (nsyn[0].fvel != osyn[0].fvel) {
            packbuf[j++] = (char)nsyn[0].fvel;
            packbuf[j++] = (char)(nsyn[0].fvel >> 8);
            packbuf[1] |= 1;
        }
        if (nsyn[0].svel != osyn[0].svel) {
            packbuf[j++] = (char)nsyn[0].svel;
            packbuf[j++] = (char)(nsyn[0].svel >> 8);
            packbuf[1] |= 2;
        }
        if (nsyn[0].avel != osyn[0].avel) {
            packbuf[j++] = (signed char)nsyn[0].avel;
            packbuf[1] |= 4;
        }
        if ((nsyn[0].bits ^ osyn[0].bits) & 0x000000ff)
            packbuf[j++] = (nsyn[0].bits & 255), packbuf[1] |= 8;
        if ((nsyn[0].bits ^ osyn[0].bits) & 0x0000ff00)
            packbuf[j++] = ((nsyn[0].bits >> 8) & 255), packbuf[1] |= 16;
        if ((nsyn[0].bits ^ osyn[0].bits) & 0x00ff0000)
            packbuf[j++] = ((nsyn[0].bits >> 16) & 255), packbuf[1] |= 32;
        if ((nsyn[0].bits ^ osyn[0].bits) & 0xff000000)
            packbuf[j++] = ((nsyn[0].bits >> 24) & 255), packbuf[1] |= 64;
        if (nsyn[0].horz != osyn[0].horz) {
            packbuf[j++] = (char)nsyn[0].horz;
            packbuf[1] |= 128;
        }
        while (syncvalhead[myconnectindex] != syncvaltail) {
            packbuf[j++] = syncval[myconnectindex][syncvaltail & (MOVEFIFOSIZ - 1)];
            syncvaltail++;
        }
        sendpacket(connecthead, (char *)packbuf, j);
        return;
    }

    for (i = connecthead; i >= 0; i = connectpoint2[i])
        if (movefifoend[i] <= movefifosendplc) {
            packbuf[0] = 127;
            for (i = connectpoint2[connecthead]; i >= 0; i = connectpoint2[i])
                sendpacket(i, (char *)packbuf, 1);
            return;
        }

    /* Build a joint frame for each completed FIFO position. */
    while (1) {
        for (i = connecthead; i >= 0; i = connectpoint2[i])
            if (playerquitflag[i] && (movefifoend[i] <= movefifosendplc))
                return;
        osyn = &inputfifo[(movefifosendplc - 1u) & (MOVEFIFOSIZ - 1)][0];
        nsyn = &inputfifo[(movefifosendplc) & (MOVEFIFOSIZ - 1)][0];
        packbuf[0] = 0;
        j = 1;
        if ((movefifosendplc & (TIMERUPDATESIZ - 1)) == 0) {
            for (i = connectpoint2[connecthead]; i >= 0; i = connectpoint2[i])
                if (playerquitflag[i])
                    packbuf[j++] = min(max(myminlag[i], -128), 127);
            for (i = connecthead; i >= 0; i = connectpoint2[i])
                myminlag[i] = 0x7fffffff;
        }
        k = j;
        for (i = connecthead; i >= 0; i = connectpoint2[i])
            j += playerquitflag[i];
        for (i = connecthead; i >= 0; i = connectpoint2[i]) {
            if (playerquitflag[i] == 0)
                continue;
            packbuf[k] = 0;
            if (nsyn[i].fvel != osyn[i].fvel) {
                packbuf[j++] = (char)nsyn[i].fvel;
                packbuf[j++] = (char)(nsyn[i].fvel >> 8);
                packbuf[k] |= 1;
            }
            if (nsyn[i].svel != osyn[i].svel) {
                packbuf[j++] = (char)nsyn[i].svel;
                packbuf[j++] = (char)(nsyn[i].svel >> 8);
                packbuf[k] |= 2;
            }
            if (nsyn[i].avel != osyn[i].avel) {
                packbuf[j++] = (signed char)nsyn[i].avel;
                packbuf[k] |= 4;
            }
            if ((nsyn[i].bits ^ osyn[i].bits) & 0x000000ff)
                packbuf[j++] = (nsyn[i].bits & 255), packbuf[k] |= 8;
            if ((nsyn[i].bits ^ osyn[i].bits) & 0x0000ff00)
                packbuf[j++] = ((nsyn[i].bits >> 8) & 255), packbuf[k] |= 16;
            if ((nsyn[i].bits ^ osyn[i].bits) & 0x00ff0000)
                packbuf[j++] = ((nsyn[i].bits >> 16) & 255), packbuf[k] |= 32;
            if ((nsyn[i].bits ^ osyn[i].bits) & 0xff000000)
                packbuf[j++] = ((nsyn[i].bits >> 24) & 255), packbuf[k] |= 64;
            if (nsyn[i].horz != osyn[i].horz) {
                packbuf[j++] = (char)nsyn[i].horz;
                packbuf[k] |= 128;
            }
            k++;
        }
        while (syncvalhead[myconnectindex] != syncvaltail) {
            packbuf[j++] = syncval[myconnectindex][syncvaltail & (MOVEFIFOSIZ - 1)];
            syncvaltail++;
        }
        for (i = connectpoint2[connecthead]; i >= 0; i = connectpoint2[i])
            if (playerquitflag[i]) {
                sendpacket(i, (char *)packbuf, j);
                if (nsyn[i].bits & (1 << 26))
                    playerquitflag[i] = 0;
            }
        movefifosendplc += (unsigned long)movesperpacket;
    }
}

/* The diagnostic screen prints only entries locked in memory. */
extern long cacnum;
typedef struct {
    long *hand, leng;
    char *lock;
} cactype;
extern cactype cac[];
extern unsigned char lumplockbyte[];
extern char score_text[], locked_cache[], locked_rts[];
extern int sprintf(char *, const char *, ...);
extern void draw_text(int, int, int, int, const char *, char);

void caches(void)
{
    short i, k;
    k = 0;
    for (i = 0; i < cacnum; i++)
        if ((*cac[i].lock) >= 200) {
            sprintf(score_text, locked_cache, (long)i, cac[i].leng, (long)*cac[i].lock);
            draw_text(0L, k, 31, -1, score_text, 1);
            k += 6;
        }
    k += 6;
    for (i = 1; i < 11; i++)
        if (lumplockbyte[i] >= 200) {
            sprintf(score_text, locked_rts, (long)i);
            draw_text(0L, k, 31, -1, score_text, 1);
            k += 6;
        }
}

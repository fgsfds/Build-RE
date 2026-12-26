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
#include "INPUT.H"
#include "BUFCLEAR.H"

extern int syncvaltail, syncvaltottail, bufferjitter, mymaxlag, otherminlag;
extern int movefifoplc, movefifosendplc, fakemovefifoplc, avgfvel, avgsvel, avgavel, avghorz;
extern unsigned avgbits;
extern char syncstat;
extern int myminlag[16], movefifoend[16], syncvalhead[16];

void clear_fifo(void)
{
    short i;
    syncvaltail = 0;
    syncvaltottail = 0;
    syncstat = 0;
    bufferjitter = 1;
    otherminlag = 0;
    mymaxlag = 0;
    movefifoplc = movefifosendplc = fakemovefifoplc = 0;
    avgfvel = avgsvel = avgavel = avghorz = avgbits = 0;
    clearbufbyte(myminlag, sizeof(myminlag), 0);
    clearbufbyte(&loc, sizeof(loc), 0);
    clearbufbyte(sync, sizeof(sync), 0);
    clearbufbyte(input_fifo, sizeof(input_fifo), 0);
    clearbuf(movefifoend, sizeof(movefifoend) / 4, 0);
    clearbuf(syncvalhead, sizeof(syncvalhead) / 4, 0);
    for (i = connecthead; i >= 0; i = connectpoint2[i])
        myminlag[i] = 0;
}

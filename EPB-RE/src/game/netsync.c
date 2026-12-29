//-------------------------------------------------------------------------
/*
Copyright (C) 1996, 2003 - 3D Realms Entertainment

This file is part of Duke Nukem 3D version 1.5 - Atomic Edition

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
*/
//-------------------------------------------------------------------------

/* EPB adaptation of GAME.C. The connected list has a valid head and
 * terminates at a negative index. Compare pending samples until the
 * first peer runs out. The sequence numbers wrap as unsigned DWORDs. */
extern short connecthead, connectpoint2[];
extern unsigned long syncvalhead[], syncvaltottail;
extern unsigned char syncval[][256];
extern unsigned char syncstat, syncstate;
/* Equal help strings occupy distinct slots in the EPB string pool. */
extern const char sync_lost[], sync_help[], missed_packet[], packet_help[];
extern void printext256(long, long, short, short, const char *, char);
#define MOVEFIFOSIZ 256

void checksync(void)
{
    long i;

    for (i = connecthead; i >= 0; i = connectpoint2[i])
        if (syncvalhead[i] == syncvaltottail)
            break;
    if (i < 0) {
        syncstat = 0;
        do {
            for (i = connectpoint2[connecthead]; i >= 0; i = connectpoint2[i])
                if (syncval[i][syncvaltottail & (MOVEFIFOSIZ - 1)] !=
                    syncval[connecthead][syncvaltottail & (MOVEFIFOSIZ - 1)])
                    syncstat = 1;
            syncvaltottail++;
            for (i = connecthead; i >= 0; i = connectpoint2[i])
                if (syncvalhead[i] == syncvaltottail)
                    break;
        } while (i < 0);
    }
    if (connectpoint2[connecthead] < 0)
        syncstat = 0;

    if (syncstat) {
        printext256(4L, 130L, 31, 0, sync_lost, 0);
        printext256(4L, 138L, 31, 0, sync_help, 0);
    }
    if (syncstate) {
        printext256(4L, 160L, 31, 0, missed_packet, 0);
        printext256(4L, 138L, 31, 0, packet_help, 0);
    }
}

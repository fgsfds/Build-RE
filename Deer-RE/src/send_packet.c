// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release.
// Adapted from NBlood/Redneck-Rampage-RE enginera/MMULTI.C for Deer.
// Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/enginera/MMULTI.C

#include "MMULTI.H"

void send_packet(long other, char *bufptr, long messleng)
{
    long i, j;

    if (numplayers < 2)
        return;

    /* Consecutive identical messages can share a position in the backup ring. */
    i = 0;
    if (bakpacketlen[other][(outcntend[other] - 1) & 255] == messleng) {
        j = bakpacketptr[other][(outcntend[other] - 1) & 255];
        for (i = messleng - 1; i >= 0; i--)
            if (bakpacketbuf[(i + j) & (BAKSIZ - 1)] != bufptr[i])
                break;
    }
    bakpacketlen[other][outcntend[other] & 255] = messleng;
    if (i < 0)
        bakpacketptr[other][outcntend[other] & 255] = j;
    else {
        bakpacketptr[other][outcntend[other] & 255] = bakpacketplc;
        for (i = 0; i < messleng; i++)
            bakpacketbuf[(bakpacketplc + i) & (BAKSIZ - 1)] = bufptr[i];
        bakpacketplc = (bakpacketplc + messleng) & (BAKSIZ - 1);
    }
    outcntend[other]++;
    lastsendtime[other] = totalclock;
    do_send_packets(other);
}

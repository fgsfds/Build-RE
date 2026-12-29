// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release.
// Adapted from NBlood/Redneck-Rampage-RE enginera/MMULTI.C for Deer.
// Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/enginera/MMULTI.C

#include "MMULTI.H"

void do_send_packets(long other)
{
    long i, j, k, messleng;
    unsigned short dacrc;

    if (outcntplc[other] == outcntend[other])
        return;

    if (outcntplc[other] + 1 == outcntend[other]) {
        k = 0;
        gcom->buffer[k++] = outcntplc[other] & 255;
        gcom->buffer[k++] = (errorgotnum[other] & 7) + ((errorresendnum[other] & 7) << 3);
        gcom->buffer[k++] = incnt[other] & 255;
        j = bakpacketptr[other][outcntplc[other] & 255];
        messleng = bakpacketlen[other][outcntplc[other] & 255];
        for (i = 0; i < messleng; i++)
            gcom->buffer[k++] = bakpacketbuf[(i + j) & (BAKSIZ - 1)];
        outcntplc[other]++;
    } else {
        /* A set high bit announces two messages. Only the first has a length field. */
        k = 0;
        gcom->buffer[k++] = outcntplc[other] & 255;
        gcom->buffer[k++] = (errorgotnum[other] & 7) + ((errorresendnum[other] & 7) << 3) + 128;
        gcom->buffer[k++] = incnt[other] & 255;
        j = bakpacketptr[other][outcntplc[other] & 255];
        messleng = bakpacketlen[other][outcntplc[other] & 255];
        gcom->buffer[k++] = (char)(messleng & 255);
        gcom->buffer[k++] = (char)(messleng >> 8);
        for (i = 0; i < messleng; i++)
            gcom->buffer[k++] = bakpacketbuf[(i + j) & (BAKSIZ - 1)];
        outcntplc[other]++;
        j = bakpacketptr[other][outcntplc[other] & 255];
        messleng = bakpacketlen[other][outcntplc[other] & 255];
        for (i = 0; i < messleng; i++)
            gcom->buffer[k++] = bakpacketbuf[(i + j) & (BAKSIZ - 1)];
        outcntplc[other]++;
    }

    dacrc = get_crc(gcom->buffer, k);
    gcom->buffer[k++] = dacrc & 255;
    gcom->buffer[k++] = dacrc >> 8;
    gcom->other = other + 1;
    gcom->numbytes = k;
    gcom->command = 1;
    int386(gcom->intnum, &regs, &regs);
}

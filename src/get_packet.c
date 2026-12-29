// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release.
// Adapted from NBlood/Redneck-Rampage-RE enginera/MMULTI.C for Deer.
// Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/enginera/MMULTI.C

#include "MMULTI.H"

void *debug_copy(void *, const void *, unsigned, const char *, int, int);
#pragma aux debug_copy modify exact [eax ebx ecx edx]

short get_packet(short *other, char *bufptr)
{
    long i, messleng;
    unsigned short dacrc;

    if (numplayers < 2)
        return 0;

    for (i = connecthead; i >= 0; i = connectpoint2[i])
        if (i != myconnectindex) {
            /* The clock and sequence additions wrap before the signed tests. */
            if (totalclock < lastsendtime[i])
                lastsendtime[i] = totalclock;
            if (totalclock > (long)((unsigned long)lastsendtime[i] + timeoutcount)) {
                errorgotnum[i] = errorfixnum[i] + 1;
                if (outcntplc[i] == outcntend[i] && (long)outcntplc[i] > 0) {
                    outcntplc[i]--;
                    lastsendtime[i] = totalclock;
                } else
                    lastsendtime[i] += (unsigned long)resendagaincount;
                do_send_packets(i);
            }
        }

    /* Deliver the second message from an earlier pair before polling again. */
    if (inlastpacket != 0) {
        inlastpacket = 0;
        *other = lastpacketfrom;
        debug_copy(bufptr, lastpacket, lastpacketleng, multi_source_name, 0x13a, 4);
        return lastpacketleng;
    }
    gcom->command = 2;
    int386(gcom->intnum, &regs, &regs);
    if (gcom->other < 0)
        return 0;

    /* The original driver supplies a valid peer and a complete packet. */
    *other = gcom->other - 1;
    messleng = gcom->numbytes;
    dacrc = (unsigned short)gcom->buffer[messleng - 2];
    dacrc += (unsigned short)gcom->buffer[messleng - 1] << 8;
    if (dacrc != get_crc(gcom->buffer, messleng - 2)) {
        errorgotnum[*other] = errorfixnum[*other] + 1;
        return 0;
    }

    while ((errorfixnum[*other] & 7) != ((gcom->buffer[1] >> 3) & 7))
        errorfixnum[*other]++;
    if ((gcom->buffer[1] & 7) != (errorresendnum[*other] & 7)) {
        errorresendnum[*other]++;
        outcntplc[*other] = (outcntend[*other] & 0xffffff00) + gcom->buffer[2];
        if ((long)outcntplc[*other] > (long)outcntend[*other])
            outcntplc[*other] -= 256;
    }

    if (gcom->buffer[0] != (incnt[*other] & 255)) {
        if ((long)((incnt[*other] - gcom->buffer[0]) & 255) > 32)
            errorgotnum[*other] = errorfixnum[*other] + 1;
        return 0;
    }
    if ((gcom->buffer[1] & 128) == 0) {
        messleng = gcom->numbytes - 5;
        debug_copy(bufptr, &gcom->buffer[3], messleng, multi_source_name, 0x190, 4);
        incnt[*other]++;
        return messleng;
    }

    messleng = (long)gcom->buffer[3] + ((long)gcom->buffer[4] << 8);
    lastpacketleng = gcom->numbytes - 7 - messleng;
    inlastpacket = 1;
    lastpacketfrom = *other;
    debug_copy(bufptr, &gcom->buffer[5], messleng, multi_source_name, 0x19f, 4);
    debug_copy(lastpacket, &gcom->buffer[messleng + 5], lastpacketleng,
               multi_source_name, 0x1a0, LAST_PACKET_SIZE);
    incnt[*other] += 2;
    return messleng;
}

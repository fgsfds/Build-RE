// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release.
// Adapted from NBlood/Redneck-Rampage-RE enginera/MMULTI.C for Deer.
// Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/enginera/MMULTI.C

#include "MMULTI.H"

/* The sender and receiver both visit the payload in reverse order. */
int get_crc(char *buffer, short length)
{
    long i, j;

    j = 0;
    for (i = length - 1; i >= 0; i--)
        j = ((j << 8) & 65535) ^ crctable[(((unsigned short)j >> 8) & 65535) ^ buffer[i]];
    return j & 65535;
}

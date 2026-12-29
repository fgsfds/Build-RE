// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release.
// Adapted from NBlood/Redneck-Rampage-RE enginera/MMULTI.C for Deer.
// Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/enginera/MMULTI.C

#include "MMULTI.H"

void init_crc(void)
{
    long i, j, k, a;

    for (j = 0; j < 256; j++) {
        k = j << 8;
        a = 0;
        for (i = 7; i >= 0; i--) {
            if (((k ^ a) & 0x8000) > 0)
                a = ((a << 1) & 65535) ^ 0x1021;
            else
                a = (a << 1) & 65535;
            k = (k << 1) & 65535;
        }
        crctable[j] = a & 65535;
    }
}

// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release.
// Adapted from NBlood/Redneck-Rampage-RE enginera/MMULTI.C for Deer.
// Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/enginera/MMULTI.C

#include "MMULTI.H"

void set_packet_timeout(long timeout, long resend)
{
    long i;
    timeoutcount = timeout;
    resendagaincount = resend;
    for (i = connecthead; i >= 0; i = connectpoint2[i])
        lastsendtime[i] = totalclock;
}

// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#ifndef EPB_GAME_SNDDIV_H
#define EPB_GAME_SNDDIV_H

/* Build divides a signed distance in 18.14 fixed point by the marker's range. */
extern int divscale14();
#pragma aux divscale14 = "mov edx, eax" "sar edx, 18" "shl eax, 14" "idiv ebx" \
    parm nomemory [eax] [ebx] modify exact [eax edx];

#endif

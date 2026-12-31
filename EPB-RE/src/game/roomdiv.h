// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#ifndef EPB_GAME_ROOMDIV_H
#define EPB_GAME_ROOMDIV_H

/* Aspect ratio for the player's current Y repeat. */
extern int divscale22();
#pragma aux divscale22 = "mov edx, eax" "sar edx, 10" "shl eax, 22" "idiv ebx" \
    parm nomemory [eax] [ebx] modify exact [eax edx];

#endif

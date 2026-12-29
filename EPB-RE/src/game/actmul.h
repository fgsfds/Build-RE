// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#ifndef EPB_GAME_ACTMUL_H
#define EPB_GAME_ACTMUL_H

/* Build signed fixed-point multiply, retaining the middle 32 bits. */
extern int mulscale16();
#pragma aux mulscale16 = "imul edx" "shrd eax, edx, 16" \
    parm nomemory [eax] [edx] modify exact [eax edx];

#endif

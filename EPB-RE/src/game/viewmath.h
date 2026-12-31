// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#ifndef EPB_GAME_VIEWMATH_H
#define EPB_GAME_VIEWMATH_H

/* Build's fixed-point camera offsets and wall distances. */
extern int mulscale28();
#pragma aux mulscale28 = "imul edx" "shrd eax, edx, 28" \
    parm nomemory [eax] [edx] modify exact [eax edx];
extern int divscale16();
#pragma aux divscale16 = "mov edx, eax" "sar edx, 16" "shl eax, 16" "idiv ebx" \
    parm nomemory [eax] [ebx] modify exact [eax edx];

#endif

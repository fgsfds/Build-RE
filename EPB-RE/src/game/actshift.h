// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#ifndef EPB_GAME_ACTSHIFT_H
#define EPB_GAME_ACTSHIFT_H

/* Signed 64-bit intermediate with a variable shift count. */
extern int mulscale();
#pragma aux mulscale = "imul edx" "shrd eax, edx, cl" \
    parm nomemory [eax] [edx] [ecx] modify exact [eax edx];

#endif

// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#ifndef EPB_GAME_MUL9_H
#define EPB_GAME_MUL9_H

/* Build signed fixed-point multiply, retaining the middle 32 bits. */
extern int mulscale9();
#pragma aux mulscale9 = "imul edx" "shrd eax, edx, 9" \
    parm nomemory [eax] [edx] modify exact [eax edx];

#endif

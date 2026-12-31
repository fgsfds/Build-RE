// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#ifndef EPB_GAME_ACTSCALE_H
#define EPB_GAME_ACTSCALE_H

/* Build's signed multiply and divide use the full intermediate in EDX:EAX. */
extern long scale(long, long, long);
#pragma aux scale = "imul edx" "idiv ecx" parm nomemory [eax] [edx] [ecx] modify exact [eax edx];

#endif

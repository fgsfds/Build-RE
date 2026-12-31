// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#ifndef EPB_GAME_MAPMATH_H
#define EPB_GAME_MAPMATH_H

#include "actabs.h"
#include "actmul.h"
#include "actshift.h"

/* Keep both low halves until after the addition. */
extern int dmulscale16();
#pragma aux dmulscale16 = "imul edx" "mov ebx, eax" "mov eax, esi" "mov esi, edx" \
    "imul edi" "add eax, ebx" "adc edx, esi" "shrd eax, edx, 16" \
    parm nomemory [eax] [edx] [esi] [edi] modify exact [eax ebx edx esi];

/* Leave the current vertical retrace, then wait for the next one. */
extern void limitrate(void);
#pragma aux limitrate = "mov dx, 0x3da" "wait1: in al, dx" "test al, 8" "jnz wait1" \
    "wait2: in al, dx" "test al, 8" "jz wait2" modify exact [eax edx];

#endif

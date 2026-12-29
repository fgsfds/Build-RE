// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#ifndef EPB_GAME_ACTSIGN_H
#define EPB_GAME_ACTSIGN_H

/* Build PRAGMAS.H. Preserve the native carry and byte result. */
extern int ksgn();
#pragma aux ksgn = "add ebx, ebx" "sbb eax, eax" "cmp eax, ebx" "adc al, 0" \
    parm nomemory [ebx] modify exact [eax ebx];

#endif

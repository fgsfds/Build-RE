// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#ifndef EPB_GAME_COPYBYTE_H
#define EPB_GAME_COPYBYTE_H

/* Build copies a byte count, with a word or doubleword loop for long spans. */
extern void copybufbyte(const void *, void *, long);
#pragma aux copybufbyte = "cmp ecx, 4" \
    "jae longcopy" \
    "test cl, 1" \
    "jz preskip" \
    "movsb" \
    "preskip: shr ecx, 1" \
    "rep movsw" \
    "jmp endit" \
    "longcopy: test edi, 1" \
    "jz skip1" \
    "movsb" \
    "dec ecx" \
    "skip1: test edi, 2" \
    "jz skip2" \
    "movsw" \
    "sub ecx, 2" \
    "skip2: mov ebx, ecx" \
    "shr ecx, 2" \
    "rep movsd" \
    "test bl, 2" \
    "jz skip3" \
    "movsw" \
    "skip3: test bl, 1" \
    "jz endit" \
    "movsb" \
    "endit:" \
    parm [esi] [edi] [ecx] modify [ebx];

#endif

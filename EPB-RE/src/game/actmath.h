// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#ifndef EPB_GAME_ACTMATH_H
#define EPB_GAME_ACTMATH_H

/* Retain Build's default integer promotions and register conventions.
 * klabs preserves the bit pattern of INT_MIN. Multiplication uses the
 * signed 64-bit intermediate. divscale17 retains native divide faults. */
extern int klabs();
#pragma aux klabs = "test eax, eax" "jns skipnegate" "neg eax" "skipnegate:" parm nomemory [eax];

extern int mulscale10();
#pragma aux mulscale10 = "imul edx" "shrd eax, edx, 10" \
    parm nomemory [eax] [edx] modify exact [eax edx];

extern int mulscale14();
#pragma aux mulscale14 = "imul edx" "shrd eax, edx, 14" \
    parm nomemory [eax] [edx] modify exact [eax edx];

extern int mulscale16();
#pragma aux mulscale16 = "imul edx" "shrd eax, edx, 16" \
    parm nomemory [eax] [edx] modify exact [eax edx];

extern int divscale17();
#pragma aux divscale17 = "mov edx, eax" "sar edx, 15" "shl eax, 17" "idiv ebx" \
    parm nomemory [eax] [ebx] modify exact [eax edx];

extern int dmulscale8();
#pragma aux dmulscale8 = "imul edx" "mov ebx, eax" "mov eax, esi" "mov esi, edx" \
    "imul edi" "add eax, ebx" "adc edx, esi" "shrd eax, edx, 8" \
    parm nomemory [eax] [edx] [esi] [edi] modify exact [eax ebx edx esi];

#endif

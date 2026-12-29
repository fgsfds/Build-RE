// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#ifndef EPB_GAME_ACTABS_H
#define EPB_GAME_ACTABS_H

/* Retain Build's default integer promotions and register conventions.
 * klabs preserves the bit pattern of INT_MIN. */
extern int klabs();
#pragma aux klabs = "test eax, eax" "jns skipnegate" "neg eax" "skipnegate:" parm nomemory [eax];

#endif

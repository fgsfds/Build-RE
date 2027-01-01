// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#ifndef EPB_GAME_MAPCOPY_H
#define EPB_GAME_MAPCOPY_H

/* Build counts doublewords for clearbuf and bytes for copybufbyte. */
extern void clearbuf(void *, long, long);
#pragma aux clearbuf = "rep stosd" parm [edi] [ecx] [eax] modify exact [edi ecx];

#include "copybyte.h"

#endif

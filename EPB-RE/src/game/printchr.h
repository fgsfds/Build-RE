// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#ifndef EPB_GAME_PRINTCHR_H
#define EPB_GAME_PRINTCHR_H

extern void printchrasm(long, long, long);
#pragma aux printchrasm = "rep stosw" parm [edi] [ecx] [eax];

#endif

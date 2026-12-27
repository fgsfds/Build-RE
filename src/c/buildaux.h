// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#ifndef BUILDAUX_H
#define BUILDAUX_H

/* PRAGMAS.H in the historical Build engine uses this register form. */
extern int klabs(int);
#pragma aux klabs = \
    "test eax, eax" \
    "jns positive" \
    "neg eax" \
    "positive:" \
    parm nomemory [eax] value [eax] modify exact [eax]

#endif

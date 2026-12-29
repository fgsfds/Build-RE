// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
// Adapted from enginera/CACHE1D.C in NBlood/Redneck-Rampage-RE
// revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.

#ifndef RDH_CACHE_H
#define RDH_CACHE_H

typedef struct {
    long *hand, leng;
    char *lock;
} cactype;
typedef char cache_descriptor_is_12[sizeof(cactype) == 12 ? 1 : -1];

extern cactype cac[];
extern long cacnum;

#endif

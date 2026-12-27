// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

/* In a single object Watcom 10 places cachelock before filehandle.
 * Link the two file-slot arrays before the cache arena contribution. */
#include "grpslot.h"

long filehandle[CACHE_FILES];
long filepos[CACHE_FILES];

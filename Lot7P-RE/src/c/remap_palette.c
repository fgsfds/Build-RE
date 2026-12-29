// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "tileart.h"
#include "palettes.h"

extern void lot7p_return_palette(void);
#pragma aux lot7p_return_palette aborts modify exact []

/* Keep the cache calculation and the lookup address in the
   registers used by the shared-exit version of this routine. */
extern long cache_left(long);
#pragma aux cache_left = parm [ecx] value [ecx] modify exact []
extern unsigned table_bytes(unsigned);
#pragma aux table_bytes = parm [eax] value [eax] modify exact []
extern const unsigned char *input_byte(const unsigned char *);
#pragma aux input_byte = parm [eax] value [eax] modify exact []

void lot7p_remap_palette(int number, const unsigned char *map)
{
    int i, j;
    unsigned long in, out;

    if (!lot7p_palette_loaded)
        lot7p_return_palette();
    if (!lot7p_shade_tables[number]) {
        lot7p_shade_tables[number] = (unsigned long)lot7p_allocate_memory((unsigned)lot7p_shade_count << 8);
        if (!lot7p_shade_tables[number]) {
            unsigned size;
            lot7p_reset_tile_cache();
            size = table_bytes((unsigned)lot7p_shade_count << 8);
            lot7p_cache_size = cache_left(lot7p_cache_size) - size;
            lot7p_shade_tables[number] = lot7p_cache_base + lot7p_cache_size;
        }
    }

    /* Preserve the flat addresses even on the final stride. */
    for (i = 0; i < 256; ++i) {
        in = lot7p_shade_tables[0] + *input_byte(map + i);
        out = lot7p_shade_tables[number] + i;
        for (j = 0; j < lot7p_shade_count; ++j) {
            *(unsigned char *)out = *(unsigned char *)in;
            in += 256;
            out += 256;
        }
    }
    lot7p_return_palette();
}

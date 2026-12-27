// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "tileart.h"
#include "artio.h"
#include "palettes.h"

extern const char lot7p_palette_filename[];
extern int lot7p_current_palette;
#pragma pack(1)
extern struct {
    unsigned char *table;
} lot7p_translucency;
#pragma pack()
extern unsigned char lot7p_translucency_enabled;

extern long lot7p_handle_length(int);
#pragma aux lot7p_handle_length modify exact [eax]
extern void lot7p_set_translucency_table(unsigned char *);
#pragma aux lot7p_set_translucency_table modify exact [eax]
extern void lot7p_set_shade_table(unsigned long);
#pragma aux lot7p_set_shade_table modify exact [eax]
extern void lot7p_return_five(void);
#pragma aux lot7p_return_five aborts modify exact []

/* Watcom register constraints for the shade selector, mirrored
   pair and diagonal. These declarations emit no instructions. */
extern int diagonal(int);
#pragma aux diagonal = parm [eax] value [eax] modify exact []
extern int active_palette(int);
#pragma aux active_palette = parm [eax] value [eax] modify exact []
extern int source_index(int);
#pragma aux source_index = parm [edx] value [edx] modify exact []
extern unsigned char *pair_table(unsigned char *);
#pragma aux pair_table = parm [ebx] value [ebx] modify exact []
extern int target_index(int);
#pragma aux target_index = parm [esi] value [esi] modify exact []

void lot7p_load_palette(void)
{
    int file, i, j;

    if (lot7p_palette_loaded)
        lot7p_return_five();
    file = lot7p_open_handle(lot7p_palette_filename, 0x202, 0x100);
    if (file != -1) {
        /* Each shade takes two 128-byte blocks. An odd block count
           includes the 255 blocks of the packed upper triangle. */
        lot7p_shade_count = (long)((unsigned long)lot7p_handle_length(file) - 768) >> 7;
        if ((lot7p_shade_count & 1) > 0) {
            lot7p_shade_count = (lot7p_shade_count - 255) >> 1;
            if (!lot7p_translucency_enabled) {
                lot7p_translucency.table = lot7p_allocate_memory(65536);
                if (lot7p_translucency.table) {
                    lot7p_set_translucency_table(lot7p_translucency.table);
                    lot7p_translucency_enabled = 1;
                } else if (lot7p_cache_size >= 262144) {
                    lot7p_reset_tile_cache();
                    lot7p_cache_size -= 65536;
                    lot7p_translucency.table = (unsigned char *)(lot7p_cache_base + lot7p_cache_size);
                    lot7p_set_translucency_table(lot7p_translucency.table);
                    lot7p_translucency_enabled = 1;
                }
            }
        } else {
            lot7p_shade_count >>= 1;
        }

        lot7p_read_handle(file, lot7p_rgb_palette, 768);
        lot7p_shade_tables[0] = (unsigned long)lot7p_allocate_memory((unsigned)lot7p_shade_count << 8);
        if (!lot7p_shade_tables[0]) {
            lot7p_reset_tile_cache();
            lot7p_cache_size -= (unsigned)lot7p_shade_count << 8;
            lot7p_shade_tables[0] = lot7p_cache_base + lot7p_cache_size;
        }
        lot7p_current_palette = 0;
        lot7p_set_shade_table(lot7p_shade_tables[0]);
        lot7p_read_handle(file, (void *)lot7p_shade_tables[active_palette(lot7p_current_palette)],
                          (unsigned)lot7p_shade_count << 8);

        if (lot7p_translucency_enabled == 1) {
            for (i = 0; i < 255; ++i) {
                lot7p_read_handle(file, &lot7p_translucency.table[(i << 8) + i + 1], 255 - i);
                for (j = i + 1; j < 256; ++j) {
                    int src = source_index((i << 8) + j);
                    unsigned char *table = pair_table(lot7p_translucency.table);
                    int dst = target_index((j << 8) + i);
                    table[dst] = table[src];
                }
            }
            for (i = 0; i < 256; ++i)
                lot7p_translucency.table[diagonal((i << 8) + i)] = i;
        }
        lot7p_close_handle(file);
    }
    /* A failed open also prevents a retry. */
    lot7p_palette_loaded = 1;
    lot7p_return_five();
}

#ifndef LOT7P_PALETTES_H
#define LOT7P_PALETTES_H

/* Table zero holds the original palette indices. Successive shades
   of the same color are 256 bytes apart. */
extern unsigned char lot7p_palette_loaded;
extern unsigned char lot7p_rgb_palette[768];
extern short lot7p_shade_count;
extern unsigned long lot7p_shade_tables[16];

#pragma pack(1)
extern struct {
    unsigned char *table;
} lot7p_translucency;
#pragma pack()

extern void *lot7p_allocate_memory(unsigned);
#pragma aux lot7p_allocate_memory modify exact [eax]
extern void lot7p_reset_tile_cache(void);
#pragma aux lot7p_reset_tile_cache modify exact [eax]

extern void lot7p_remap_palette(int, const unsigned char *);
#pragma aux lot7p_remap_palette modify exact [eax edx]

#endif

// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "maptypes.h"
#include "sprlist.h"
#include "tileart.h"

extern short lot7p_view_angles[320], lot7p_wall_count;
extern long lot7p_view_left, lot7p_view_top, lot7p_view_right, lot7p_view_bottom;
extern long lot7p_view_left_copy, lot7p_view_width, lot7p_view_frame_offset;
extern long lot7p_width_ratio, lot7p_inverse_width_ratio;
extern long lot7p_initial_upper[320], lot7p_initial_lower[320];
extern void lot7p_load_tile(short);
#pragma aux lot7p_load_tile parm [eax] modify exact [eax]
extern long divscale(long, long, int);
#pragma aux divscale = "mov edx,eax" "sar edx,31" "shld edx,eax,cl" "shl eax,cl" "idiv ebx" parm [eax] [ebx] [ecx] value [eax] modify exact [eax ebx ecx edx]
extern void release_view(void);
#pragma aux release_view = "add esp,8" modify exact []
extern void lot7p_return_six(void);
#pragma aux lot7p_return_six aborts modify exact []

/* Sum odd powers for the left half of the view and reflect the angles.
   Each term uses the low 32 bits of the product before signed division. */
void lot7p_build_view_angles(long width)
{
    long i, n, angle, power, factor;

    for (i = 0; i <= (width >> 1); ++i) {
        angle = (i << 15) / (width >> 1) - 32768;
        power = angle;
        factor = -((angle * angle) >> 15);
        for (n = 3; n < 256 - ((i >> 1) << 2); n += 2) {
            power = (unsigned long)power * factor;
            angle += power / (n << 15);
            power >>= 15;
        }
        lot7p_view_angles[i] = (long)((unsigned long)angle << 16) / 0x6487ed;
        if (width - i < 320)
            lot7p_view_angles[width - i] = -lot7p_view_angles[i];
    }
    release_view();
    lot7p_return_six();
}

void lot7p_set_view_window(long left, long top, long right, long bottom)
{
    long i;

    lot7p_view_left = left;
    lot7p_view_top = top;
    lot7p_view_right = right;
    lot7p_view_bottom = bottom;
    lot7p_view_width = right - left + 1;
    lot7p_width_ratio = divscale(lot7p_view_width, 320, 16);
    lot7p_inverse_width_ratio = divscale(320, lot7p_view_width, 16);
    lot7p_view_left_copy = left;
    lot7p_build_view_angles(lot7p_view_width);
    for (i = 0; i < lot7p_view_width; ++i) {
        lot7p_initial_upper[i] = 100 - ((bottom - top + 1) >> 1);
        lot7p_initial_lower[i] = bottom - top + 1 + lot7p_initial_upper[i];
    }
    lot7p_view_frame_offset = (top - lot7p_initial_upper[0]) * 320 + left;
    if (lot7p_view_width < 320) {
        for (i = lot7p_view_width; i < 320; ++i) {
            lot7p_initial_upper[i] = 1;
            lot7p_initial_lower[i] = 0;
        }
    }
}

void lot7p_cache_map_tiles(void)
{
    long i;
    short index;

    for (i = 0; i < lot7p_sector_count; ++i) {
        index = lot7p_sectors[i].ceiling_tile;
        if (lot7p_tile_cache[index] == -1UL)
            lot7p_load_tile(index);
        index = lot7p_sectors[i].floor_tile;
        if (lot7p_tile_cache[index] == -1UL)
            lot7p_load_tile(index);
    }
    for (i = 0; i < lot7p_wall_count; ++i) {
        index = lot7p_walls[i].tile;
        if (lot7p_tile_cache[index] == -1UL)
            lot7p_load_tile(index);
    }
    i = 0;
    do {
        if (lot7p_sprites[i].status < MAX_LISTS) {
            index = lot7p_sprites[i].tile;
            if (lot7p_tile_cache[index] == -1UL)
                lot7p_load_tile(index);
        }
        ++i;
    } while (i < MAX_SPRITES);
}

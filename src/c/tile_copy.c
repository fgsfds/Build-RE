// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "tileart.h"

extern void lot7p_load_tile(short);
#pragma aux lot7p_load_tile parm [eax] modify exact [eax]

void lot7p_tile_copy(long, long, long, long, long, long, long, long);
#pragma aux lot7p_tile_copy parm routine [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx]

void lot7p_tile_copy(long src, long src_x, long src_y, long width, long height,
                     long dst, long dst_x, long dst_y)
{
    unsigned char *from, *to, pixel;
    long src_w, src_h, dst_w, dst_h, i, j, x1, y1, x2, y2;

    src_w = lot7p_tile_widths[src];
    src_h = lot7p_tile_heights[src];
    dst_w = lot7p_tile_widths[dst];
    dst_h = lot7p_tile_heights[dst];
    if ((src_w > 0) && (src_h > 0) && (dst_w > 0) && (dst_h > 0)) {
        if (lot7p_tile_cache[src] == ~0UL)
            lot7p_load_tile(src);
        if (lot7p_tile_cache[dst] == ~0UL)
            lot7p_load_tile(dst);

        /* Wrap source coordinates and clip only the destination.
           Palette index 255 is transparent. */
        x1 = src_x;
        for (i = 0; i < width; i++) {
            y1 = src_y;
            for (j = 0; j < height; j++) {
                x2 = (unsigned long)dst_x + i;
                y2 = (unsigned long)dst_y + j;
                if ((x2 >= 0) && (y2 >= 0) && (x2 < dst_w) && (y2 < dst_h)) {
                    from = (unsigned char *)(lot7p_tile_cache[src] + x1 * src_h + y1);
                    to = (unsigned char *)(lot7p_tile_cache[dst] + x2 * dst_h + y2);
                    pixel = *from;
                    if (pixel != 255)
                        *to = pixel;
                }
                y1++;
                if (y1 >= src_h)
                    y1 = 0;
            }
            x1++;
            if (x1 >= src_w)
                x1 = 0;
        }
    }
}

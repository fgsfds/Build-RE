// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "tileart.h"
#include "engtabs.h"

extern short lot7p_texture_tile;
extern int lot7p_view_frame_offset, lot7p_clip_upper[], lot7p_clip_lower[];
extern void lot7p_draw_translucent_column(int x);
extern void vga_out(unsigned, unsigned);
#pragma aux vga_out = "out dx, ax" parm [edx] [eax] modify exact [edx eax]

/* The caller supplies a clipped span. As in the original, each skip
   loop reads the clip arrays before testing the right edge. */
void lot7p_draw_translucent_pass(int first, int last)
{
    int x, start;
    unsigned char end, plane;

    if (lot7p_tile_widths[lot7p_texture_tile] <= 0 ||
        lot7p_tile_heights[lot7p_texture_tile] <= 0)
        return;
    /* Planar VGA writes one plane at a time. Only the low two bits
       of the viewport's byte offset affect the starting plane. */
    if (lot7p_setup[0] == 0) {
        end = plane = (first + lot7p_view_frame_offset) & 3;
        if (last - first < 4)
            end = (last + 1 + lot7p_view_frame_offset) & 3;
        start = first;
        do {
            vga_out(0x3c4, ((1 << plane) << 8) + 2);
            vga_out(0x3ce, ((short)((unsigned short)plane & 3) << 8) + 4);
            x = start;
            while (lot7p_clip_upper[x] > lot7p_clip_lower[x] && x <= last)
                x += 4;
            while (x <= last) {
                lot7p_draw_translucent_column(x);
                x += 4;
            }
            plane = (plane + 1) & 3;
            start++;
        } while (plane != end);
    } else {
        x = first;
        while (lot7p_clip_upper[x] > lot7p_clip_lower[x] && x <= last)
            x++;
        while (x <= last) {
            lot7p_draw_translucent_column(x);
            x++;
        }
    }
}

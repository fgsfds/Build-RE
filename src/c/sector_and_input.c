// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "maptypes.h"

extern int lot7p_point_in_sector(long, long, short);
#pragma aux lot7p_point_in_sector modify exact [eax ebx edx]

void lot7p_update_sector(long x, long y, short *sector)
{
    short i, first, end, neighbor;

    if (*sector >= 0 && *sector < lot7p_sector_count)
        if (lot7p_point_in_sector(x, y, *sector))
            return;
    /* Even a rejected hint enters the neighbor walk. */
    first = LOT7P_SECTOR_PTR(*sector)->first_wall;
    end = LOT7P_SECTOR_PTR(*sector)->wall_count + first - 1;
    for (i = first; i <= end; ++i) {
        neighbor = lot7p_walls[i].adjacent;
        if (neighbor >= 0 && lot7p_point_in_sector(x, y, neighbor) == 1) {
            *sector = neighbor;
            return;
        }
    }
    for (neighbor = 0; neighbor < lot7p_sector_count; ++neighbor)
        if (lot7p_point_in_sector(x, y, neighbor) == 1) {
            *sector = neighbor;
            return;
        }
    *sector = -1;
}

extern short lot7p_sine[2048];

extern long mulscale(long, short, int);
#pragma aux mulscale = "imul ebx" "shrd eax,edx,cl" parm [eax] [ebx] [ecx] value [eax] modify exact [eax ebx ecx edx]

void lot7p_rotate_point(long cx, long cy, long x, long y, short angle,
                        long *out_x, long *out_y)
{
    /* Shift each product before adding. Combining the products changes
       the rounding of negative and fractional results. */
    *out_x = (unsigned long)cx
           + mulscale((unsigned long)x - cx, lot7p_sine[(angle + 2560) & 2047], 14)
           - mulscale((unsigned long)y - cy, lot7p_sine[(angle + 2048) & 2047], 14);
    *out_y = (unsigned long)cy
           + mulscale((unsigned long)y - cy, lot7p_sine[(angle + 2560) & 2047], 14)
           + mulscale((unsigned long)x - cx, lot7p_sine[(angle + 2048) & 2047], 14);
}

extern void mouse_motion(short *, short *);
#pragma aux mouse_motion = "mov ax,11" "int 33h" "mov [esi],cx" "mov [edi],dx" parm [esi] [edi] modify exact [eax ebx ecx edx]
extern void mouse_buttons(short *);
#pragma aux mouse_buttons = "mov ax,5" "int 33h" "mov [esi],ax" parm [esi] modify exact [eax ebx ecx edx]

void lot7p_read_mouse_motion(short *x, short *y, short *buttons)
{
    mouse_motion(x, y);
    mouse_buttons(buttons);
}

extern void print_screen(void);
#pragma aux print_screen = "int 5" modify exact []

void lot7p_bios_print_screen(void)
{
    print_screen();
}

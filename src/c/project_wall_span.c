// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

/* Project a wall onto the horizontal screen interval. An
   unvisited neighbor within 32 units of its portal joins the stack
   even if this wall is later culled. */
#include "maptypes.h"
#include "engtabs.h"

extern long lot7p_view_x, lot7p_view_y, lot7p_view_sin, lot7p_view_cos, lot7p_view_width;
extern short lot7p_sector_stack[], lot7p_sector_stack_count;
extern unsigned char lot7p_visited_sectors[1024];
extern short lot7p_scan_count, lot7p_scan_wall[], lot7p_scan_sector[];
extern long lot7p_scan_left[], lot7p_scan_right[];
extern long lot7p_scan_left_depth[], lot7p_scan_right_depth[];
extern long lot7p_scan_left_x[], lot7p_scan_right_x[], lot7p_scan_left_z[], lot7p_scan_right_z[];
/* Both exits share the 36-byte cleanup and five saved registers
   with the wall ordering test. */
extern long lot7p_return_span(long);
#pragma aux lot7p_return_span aborts parm [eax] modify exact []
extern long dmulscale(long, long, long, long, int);
#pragma aux dmulscale = "imul ebx" "xchg eax,esi" "mov ebx,edx" "imul edi" \
    "add eax,esi" "adc edx,ebx" "shrd eax,edx,cl" \
    parm [eax] [ebx] [esi] [edi] [ecx] value [eax] modify exact [eax ebx ecx edx esi edi]
extern long scale(long, long, long);
#pragma aux scale = "imul ebx" "idiv ecx" parm [eax] [ebx] [ecx] value [eax] modify exact [eax ebx ecx edx]
extern int magnitude(int);
#pragma aux magnitude = "or eax, eax" "jns short nonneg" "neg eax" "nonneg:" parm [eax] value [eax] modify exact [eax]

extern unsigned table_root(int);
#pragma aux table_root = \
    "or eax, eax" "jz short done" "jns short lookup" "neg eax" \
    "lookup: bsr ecx, eax" "cmp ecx, 11" "jge short rescale" \
    "mov eax, lot7p_sqrt_table[eax*4]" "shr eax, 10" "jmp done" \
    "rescale: sub cl, 9" "and cl, 0feh" "shr eax, cl" \
    "mov eax, lot7p_sqrt_table[eax*4]" "shr cl, 1" "shl eax, cl" \
    "shr eax, 10" "done:" parm [eax] value [eax] modify exact [eax ebx ecx edx]

#define WALL_FLAGS(i) (lot7p_walls[i].reserved[0])
#define N lot7p_scan_count
#define LEFT lot7p_scan_left[N]
#define RIGHT lot7p_scan_right[N]
#define LEFT_Z lot7p_scan_left_depth[N]
#define RIGHT_Z lot7p_scan_right_depth[N]
#define WIDTH lot7p_view_width
#define COS lot7p_view_cos
#define SIN lot7p_view_sin
#define DIFF(a,b) ((unsigned long)(a) - (b))
#define PRODUCT(a,b) ((long)((unsigned long)(a) * (b)))

/* Set the result in EAX before publishing the additional scan.
   This register contract emits no instructions. */
extern long visible(long);
#pragma aux visible = parm [eax] value [eax] modify exact []

long lot7p_project_wall_span(short sector, short n)
{
    long x1, y1, x2, y2, xp1, yp1, xp2, yp2, length, denom;
    short next;
    long result;

    x1 = DIFF(lot7p_walls[n].x, lot7p_view_x);
    y1 = DIFF(lot7p_walls[n].y, lot7p_view_y);
    x2 = DIFF(lot7p_walls[lot7p_walls[n].point2].x, lot7p_view_x);
    y2 = DIFF(lot7p_walls[lot7p_walls[n].point2].y, lot7p_view_y);
    /* Bit 5 at byte 10 blocks the near-portal shortcut. */
    next = lot7p_walls[n].adjacent;
    if (next >= 0 && !(WALL_FLAGS(n) & 32) && !lot7p_visited_sectors[next]) {
        length = table_root(DIFF(x2, x1) * DIFF(x2, x1) + DIFF(y2, y1) * DIFF(y2, y1));
        if (length > 0 && magnitude(DIFF(PRODUCT(x1, y2), PRODUCT(x2, y1))) <= (length << 5))
            lot7p_sector_stack[lot7p_sector_stack_count++] = next;
    }

    xp1 = dmulscale(y1, COS, 0UL - x1, SIN, 14);
    yp1 = dmulscale(x1, COS, y1, SIN, 14);
    xp2 = dmulscale(y2, COS, 0UL - x2, SIN, 14);
    yp2 = dmulscale(x2, COS, y2, SIN, 14);
    if (PRODUCT(xp1, yp2) > PRODUCT(xp2, yp1))
        return lot7p_return_span(0);
    if (yp1 <= 0 && yp2 <= 0)
        return lot7p_return_span(0);

    /* Clip at x = -depth and x = depth. Round nonnegative
       projections up one column. Store the last included column on the right. */
    if (xp1 >= (long)(0UL - yp1)) {
        if (xp1 > yp1 || yp1 == 0)
            return lot7p_return_span(0);
        LEFT = (WIDTH >> 1) + scale(xp1, WIDTH >> 1, yp1);
        if (xp1 >= 0) ++LEFT;
        if (LEFT >= WIDTH) LEFT = WIDTH - 1;
        LEFT_Z = yp1;
    } else {
        if (xp2 < (long)(0UL - yp2))
            return lot7p_return_span(0);
        LEFT = 0;
        denom = DIFF(yp1, yp2) + xp1 - xp2;
        if (!denom)
            return lot7p_return_span(0);
        LEFT_Z = (unsigned long)yp1 + scale(DIFF(yp2, yp1), (unsigned long)xp1 + yp1, denom);
    }
    if (xp2 <= yp2) {
        if (xp2 < (long)(0UL - yp2) || yp2 == 0)
            return lot7p_return_span(0);
        RIGHT = (WIDTH >> 1) + scale(xp2, WIDTH >> 1, yp2) - 1;
        if (xp2 >= 0) ++RIGHT;
        if (RIGHT >= WIDTH) RIGHT = WIDTH - 1;
        RIGHT_Z = yp2;
    } else {
        if (xp1 > yp1)
            return lot7p_return_span(0);
        RIGHT = WIDTH - 1;
        denom = DIFF(xp2, xp1) + yp1 - yp2;
        if (!denom)
            return lot7p_return_span(0);
        RIGHT_Z = (unsigned long)yp1 + scale(DIFF(yp2, yp1), DIFF(yp1, xp1), denom);
    }

    if (LEFT_Z <= 0 || RIGHT_Z <= 0 || LEFT > RIGHT)
        return lot7p_return_span(0);
    lot7p_scan_sector[N] = sector;
    lot7p_scan_wall[N] = n;
    lot7p_scan_left_x[N] = xp1;
    lot7p_scan_left_z[N] = yp1;
    lot7p_scan_right_x[N] = xp2;
    lot7p_scan_right_z[N] = yp2;
    result = visible(1);
    ++N;
    return lot7p_return_span(result);
}

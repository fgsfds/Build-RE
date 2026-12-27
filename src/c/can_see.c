// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "maptypes.h"

extern short lot7p_sector_queue[];
extern int lot7p_intersect_segments(long, long, long, long, long, long,
                                    long, long, long, long, long *, long *, long *, int);
#pragma aux lot7p_intersect_segments modify exact [eax edx ebx ecx]
extern int lot7p_return_visibility(int);
#pragma aux lot7p_return_visibility aborts parm [eax] modify exact [eax]

/* The shared tile exit pops EBP, EDI, ESI and four stack arguments. */
extern int release_visibility(int);
#pragma aux release_visibility = "add esp,40" parm [eax] value [eax] modify exact []

/* Keep the first wall endpoint's Y in EBX while loading point2. */
extern long start_y_value(long);
#pragma aux start_y_value = parm [ebx] value [ebx] modify exact []

int lot7p_can_see(long x1, long y1, long z1, short sector1,
                  long x2, long y2, long z2, short sector2)
{
    short i, j, first, room, wall, last, next, length, found;
    long ax, ay, bx, by, x, y, z;
    int visible;

    if (x1 == x2 && y1 == y2)
        goto clear;

    /* This version seeds both endpoints, even if they share a sector.
       A clear path exhausts the queue without crossing a closed wall. */
    lot7p_sector_queue[0] = sector1;
    lot7p_sector_queue[1] = sector2;
    i = 0;
    length = 2;
    for (;; ++i) {
        if (length <= i)
            goto clear;
        room = lot7p_sector_queue[i];
        first = lot7p_sectors[room].first_wall;
        last = first + lot7p_sectors[room].wall_count - 1;
        for (wall = first; wall <= last; ++wall) {
            ax = lot7p_walls[wall].x;
            ay = start_y_value(lot7p_walls[wall].y);
            bx = lot7p_walls[lot7p_walls[wall].point2].x;
            by = lot7p_walls[lot7p_walls[wall].point2].y;
            if (lot7p_intersect_segments(x1, y1, z1, x2, y2, z2, ax, ay, bx, by,
                                         &x, &y, &z, 0) != 1)
                continue;
            next = lot7p_walls[wall].adjacent;
            if (next == -1) {
blocked:
                visible = 0;
                goto done;
            }
            if (z <= lot7p_sectors[room].ceiling || z >= lot7p_sectors[room].floor)
                goto blocked;
            if (z <= lot7p_sectors[next].ceiling || z >= lot7p_sectors[next].floor)
                goto blocked;
            /* A hit skips the append. Only an exhausted search reaches
               the flag test in this version. */
            found = 0;
            for (j = 0; j < length; ++j)
                if (lot7p_sector_queue[j] == next) {
                    found = 1;
                    goto next_wall;
                }
            if (!found)
                lot7p_sector_queue[length++] = next;
next_wall:
            ;
        }
    }
clear:
    visible = 1;
done:
    return lot7p_return_visibility(release_visibility(visible));
}

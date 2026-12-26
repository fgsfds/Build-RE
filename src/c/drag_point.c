// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "maptypes.h"

extern int lot7p_previous_wall(short);
#pragma aux lot7p_previous_wall modify exact [eax]

/* Register constraints for the two directions of the walk. These
   identities emit no code. A previous-wall lookup preserves the point. */
extern int forward_index(int);
#pragma aux forward_index = parm [eax] value [eax] modify exact []
extern int reverse_index(int);
#pragma aux reverse_index = parm [edx] value [edx] modify exact []
extern int wall_budget(int);
#pragma aux wall_budget = parm [edx] value [edx] modify exact []
extern short wall_link(short);
#pragma aux wall_link = parm [si] value [si] modify exact []
extern short wall_id(short);
#pragma aux wall_id = parm [dx] value [dx] modify exact []

void lot7p_drag_point(short original, long x, long y)
{
    short point, left;

    lot7p_walls[original].x = x;
    lot7p_walls[original].y = y;
    left = 4096;
    point = wall_id(original);
    do {
        point = lot7p_walls[forward_index(point)].opposite;
        point = wall_id(point);
        if (point >= 0)
            goto forward;
        point = wall_id(original);
        do {
            if (lot7p_walls[lot7p_previous_wall(point)].opposite < 0)
                return;
            point = lot7p_walls[reverse_index(lot7p_previous_wall(point))].opposite;
            lot7p_walls[point].x = x;
            lot7p_walls[point].y = y;
            --left;
        } while (point != original && left > 0);
        return;

    forward:
        point = lot7p_walls[point].point2;
        lot7p_walls[point].x = x;
        lot7p_walls[point].y = y;
        --left;
    } while (point != original && left > 0);
}

/* Both exits jump to a shared sequence that returns EBX in EAX and
   restores the registers saved by lot7p_previous_wall. */
extern void lot7p_return_wall(int);
#pragma aux lot7p_return_wall aborts parm [ebx] modify exact []

int lot7p_previous_wall(short point)
{
    int index = point;
    int left = wall_budget(4096);
    short next;

    for (;;) {
        next = wall_link(lot7p_walls[index].point2);
        if (point == next || left <= 0)
            break;
        index = next;
        --left;
    }
    if (left > 0)
        lot7p_return_wall(index);
    lot7p_return_wall(point);
}

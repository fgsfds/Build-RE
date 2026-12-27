#include "maptypes.h"

/* Empty Watcom register contracts keep the two endpoints and the
   intermediate products in their original registers. */
short first_wall(short);
#pragma aux first_wall = parm [dx] value [dx] modify exact []
short last_wall(short);
#pragma aux last_wall = parm [ax] value [ax] modify exact []
long near_x(long);
#pragma aux near_x = parm [ebx] value [ebx] modify exact []
long far_x(long);
#pragma aux far_x = parm [ecx] value [ecx] modify exact []
long right_x(unsigned long);
#pragma aux right_x = parm [ebx] value [ebx] modify exact []
long product(unsigned long);
#pragma aux product = parm [edi] value [edi] modify exact []

/* The incoming sector is a promoted int. The original entry tests BX
   and narrows the local parameter before indexing the sector table. */
int lot7p_point_in_sector(long, long, int);

int lot7p_point_in_sector(x, y, sector)
long x, y;
short sector;
{
    short i, end, inside, first;
    long x1, x2, y1, y2, tmp;

    if (sector < 0 || sector >= lot7p_sector_count)
        return -1;
    inside = 0;
    first = first_wall(lot7p_sectors[sector].first_wall);
    end = last_wall(lot7p_sectors[sector].wall_count + first - 1);
    for (i = first; i <= end; ++i) {
        x1 = lot7p_walls[i].x;
        x2 = lot7p_walls[lot7p_walls[i].point2].x;
        if (x1 >= x || x2 >= x) {
            y1 = lot7p_walls[i].y;
            y2 = lot7p_walls[lot7p_walls[i].point2].y;
            if (y1 > y2) {
                tmp = x1; x1 = x2; x2 = tmp;
                tmp = y1; y1 = y2; y2 = tmp;
            }
            /* Include only one endpoint at a shared vertex. The original
               products wrap to 32 bits before the signed comparison. */
            if (y1 <= y && y2 > y) {
                tmp = product(((unsigned long)y - y2) * near_x(x1));
                x1 = right_x(((unsigned long)y1 - y) * far_x(x2));
                x1 = right_x((unsigned long)x1 + tmp);
                if (x1 <= (long)(((unsigned long)y1 - y2) * x))
                    inside ^= 1;
            }
        }
    }
    return inside;
}

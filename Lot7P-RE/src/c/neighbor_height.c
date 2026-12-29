#include "maptypes.h"

/* Empty register contracts describe the original partial-register ABI.
   The loop adds the wall indices in full registers but only observes the
   signed low words, even when the high words carry unrelated values. */
unsigned wall_count(short);
#pragma aux wall_count = parm [ax] value [eax] modify exact []
unsigned first_wall(short);
#pragma aux first_wall = parm [di] value [edi] modify exact []
int sector_offset(int);
#pragma aux sector_offset = parm [eax] value [eax] modify exact []
short selection(short);
#pragma aux selection = parm [cx] value [cx] modify exact []
long candidate(long);
#pragma aux candidate = parm [edx] value [edx] modify exact []

#define SECTOR_AT(pos) (*(const struct sector *)((const unsigned char *)&lot7p_sectors + (pos)))
#define ADJACENT(pos)  (((const struct wall *)((const unsigned char *)&lot7p_walls + (pos)))->adjacent)

/* Select the closest floor or ceiling strictly on the requested side of z.
   The two selectors arrive in EBX and ECX. Only BX and CX are significant. */
int lot7p_neighbor_height(short sector, long z, int floor, int direction)
{
    long best, height;
    short result;
    unsigned i;
    int offset, at;
    struct { unsigned end; int floor, direction; } search;

    search.floor = floor;
    search.direction = direction;
    best = (long)(0x7fffffffUL + (selection((short)direction) != 1));
    result = selection(-1);
    at = sector_offset(sector * (int)sizeof(struct sector));
    i = first_wall(SECTOR_AT(at).first_wall);
    search.end = wall_count(SECTOR_AT(at).wall_count) + i - 1;
    for (; (short)i <= (short)search.end; ++i) {
        offset = (short)i * (int)sizeof(struct wall);
        if (ADJACENT(offset) < 0)
            continue;
        if ((short)search.floor == 1) {
            height = lot7p_sectors[ADJACENT(offset)].floor;
            if ((short)search.direction == 1) {
                if (height <= z || height >= best)
                    continue;
            } else {
                if (height >= z || height <= best)
                    continue;
                height = candidate(height);
            }
        } else {
            height = lot7p_sectors[ADJACENT(offset)].ceiling;
            if ((short)search.direction == 1) {
                if (height <= z || height >= best)
                    continue;
            } else if (height >= z || height <= best) {
                continue;
            }
        }
        best = candidate(height);
        result = ADJACENT(offset);
    }
    return selection(result);
}

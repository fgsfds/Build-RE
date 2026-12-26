#include "HUNT.H"

void toggle_hunt_map(void)
{
    int i;
    for (i = 0; i < 1024; i++)
        map_sectors[i >> 3] |= 1 << (i & 7);
    for (i = 0; i < 8192; i++)
        map_walls[i >> 3] |= 1 << (i & 7);
    map_enabled ^= 1;
}

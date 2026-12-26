#include "HUNT.H"

int valid_hunt_sector(int sector)
{
    if (sector < 0 || sector >= numsectors)
        return 0;
    return 1;
}

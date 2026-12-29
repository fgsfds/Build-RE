#include "HUNT.H"

int acquire_hunt_timer3(unsigned delay)
{
    if (timer3 != 0)
        return 0;
    timer3 = delay;
    return 1;
}

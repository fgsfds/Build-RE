#include "HUNT.H"

int acquire_hunt_timer2(unsigned delay)
{
    if (timer2 != 0)
        return 0;
    timer2 = delay;
    return 1;
}

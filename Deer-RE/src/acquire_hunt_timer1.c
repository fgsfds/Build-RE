#include "HUNT.H"

int acquire_hunt_timer1(unsigned delay)
{
    if (timer1 != 0)
        return 0;
    timer1 = delay;
    return 1;
}

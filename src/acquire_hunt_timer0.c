#include "HUNT.H"

int acquire_hunt_timer0(unsigned delay)
{
    if (timer0 != 0)
        return 0;
    timer0 = delay;
    return 1;
}

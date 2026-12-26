#include "HUNT.H"

short random_target_speed(void)
{
    int remainder = hunt_random() % 224;
    return (short)(remainder + 64);
}

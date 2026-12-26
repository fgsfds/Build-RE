#include "MCRUN.H"

uint32 mc_rocket_mode(void)
{
    /* Settings report MEMORY for mode 1 and DISK for mode 2. */
    return ((mc_flags1 & 1) != 0) + 1;
}

/* Both pointer checks use the same comparison and Pascal return. */
#include "MCNULL.H"

uint8 __pascal mc_near_pointer_small(uint32 pointer)
{
    return mc_near_extent > pointer;
}

uint8 __pascal mc_far_pointer_small(uint32 pointer)
{
    return mc_far_extent > pointer;
}

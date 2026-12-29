#include "MCOPS.H"

uint32 mc_checked_size(uint32 pointer)
{
    return mc_allocation_size(pointer);
}

/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
#include "MCSTATE.H"

uint32 mc_allocation_calls(void)
{
    return mc_add_count;
}

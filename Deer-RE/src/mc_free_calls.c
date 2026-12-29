/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
#include "MCSTATE.H"

uint32 mc_free_calls(void)
{
    return mc_remove_count;
}

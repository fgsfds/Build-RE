/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
#include "MCSTATE.H"

uint32 mc_removed_bytes(void)
{
    return mc_total_removed;
}

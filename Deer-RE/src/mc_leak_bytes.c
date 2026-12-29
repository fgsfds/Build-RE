/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
#include "MCSTATE.H"

uint32 mc_leak_bytes(void)
{
    return mc_leaked_bytes;
}

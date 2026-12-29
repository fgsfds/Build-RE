/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCNULL.H"

void mc_reset_nulls(void)
{
    mc_reset_far_null();
    mc_reset_near_null();
}

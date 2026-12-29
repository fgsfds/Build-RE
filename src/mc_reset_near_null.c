/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCNULL.H"

void mc_reset_near_null(void)
{
    if ((mc_flags0 & 16) && mc_enabled) {
        mc_near_null_word = 0;
        mc_trace_flags &= ~1;
    }
}

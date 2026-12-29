/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCSTACK.H"

void mc_clear_stack_failure(void)
{
    mc_stack_state &= ~2;
}

/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCSTACK.H"

void mc_signal_stack_failure(void)
{
    mc_stack_state |= 4;
    mc_stack_state &= ~8;
    mc_dispatch_stack_failure();
}

/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCSTACK.H"

uint32 mc_mark_stack_failure(void)
{
    uint32 old = (mc_stack_state & 2) != 0;
    mc_stack_state |= 2;
    mc_raise(15);
    return old;
}

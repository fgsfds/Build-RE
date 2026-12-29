/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCSTACK.H"

runtime_callback *mc_get_stack_callback(void)
{
    return mc_stack_callback;
}

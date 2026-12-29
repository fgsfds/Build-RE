/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCSTACK.H"

runtime_callback *__pascal mc_set_stack_callback(runtime_callback *callback)
{
    runtime_callback *old = mc_stack_callback;
    mc_stack_callback = callback;
    return old;
}

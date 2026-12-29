/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCTREE.H"

uint32 __pascal mc_tree_step(struct mc_allocation *record)
{
    mc_tree_key.value = (uint32)record;
    mc_tree_status_value = (short)step_handle_store(mc_tree_handle, &mc_tree_key);
    return mc_tree_status_value;
}

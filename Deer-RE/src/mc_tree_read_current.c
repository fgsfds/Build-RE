/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCTREE.H"

/* The tree backend returns a signed status in AX. Both entries sign-extend it. */
uint32 mc_tree_read_current(void)
{
    mc_tree_status_value = (short)update_handle_record(mc_tree_handle, &mc_tree_key);
    return mc_tree_status_value;
}

uint32 mc_tree_first(void)
{
    mc_tree_status_value = (short)lookup_handle_entry(mc_tree_handle, (struct handle_record *)0);
    return mc_tree_status_value;
}

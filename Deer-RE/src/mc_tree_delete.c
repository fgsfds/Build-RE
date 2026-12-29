/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCTREE.H"

uint32 __pascal mc_tree_delete(uint32 address)
{
    struct handle_record key;
    key.key = address;
    key.value = 0;
    key.flags = 0;
    mc_tree_status_value = (short)erase_handle_entry(mc_tree_handle, &key);
    if (!mc_tree_status_value && mc_tree_count_value > 0)
        --mc_tree_count_value;
    return mc_tree_status_value;
}

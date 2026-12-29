/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCTREE.H"

void mc_tree_close(void)
{
    if (mc_tree_handle)
        close_handle_store(mc_tree_handle);
}

/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCTREE.H"

uint32 mc_tree_disk_rocket(void)
{
    uint16 flags;

    mark_handle_store(&flags);
    return (flags & 0x8000) != 0;
}

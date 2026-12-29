/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCTREE.H"

void mc_free(uint32);
#pragma aux mc_free modify exact [eax]

uint32 __pascal mc_tree_open(uint32 size, uint32 mode, const char *prefix, uint16 pool)
{
    uint16 flags;
    char *name;

    mark_handle_store(&flags);
    mc_tree_status_value = 0;
    mc_tree_count_value = 0;
    mc_tree_key.flags |= 3;
    mc_tree_record_size = size;
    if (!prefix)
        prefix = mc_default_directory;
    name = mc_make_tree_filename(prefix);
    mc_tree_status_value = (short)open_handle_store(&mc_tree_handle, (uint32)name,
                                                   mode == 1 ? 4 : 8, (uint16)size, 0, pool);
    if (name)
        mc_free((uint32)name);
    return mc_tree_status_value;
}

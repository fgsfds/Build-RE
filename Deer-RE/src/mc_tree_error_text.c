/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCTREE.H"

char *__pascal mc_tree_error_text(uint32 error)
{
    return mc_tree_error_strings[error];
}

#include "HANDLES.H"

short insert_handle_node(void)
{
    short depth = active_handle->depth, split = 0, width = 2, slot;
    struct handle_node *node = active_handle->current;
    if (!(active_handle->flags76 & 2) && node->count > 54 && (active_handle->flags & 0x800))
        restore_handle_context(active_handle->context, 3);
    for (;;) {
        if (!(node->flags & 4))
            width = 3;
        slot = active_handle->path[depth].slot + width;
        active_handle->path[depth].slot = slot;
        if (node->count <= 54) {
            insert_handle_words(node, slot, width);
            active_handle->status = 0;
            break;
        }
        split = 1;
        split_handle_node(node, slot, depth);
        --depth;
        if (depth < 0) {
            grow_handle_root();
            depth = 0;
            break;
        }
        node = fetch_handle_node(depth, active_handle->path[depth].id);
        width = 2;
    }
    active_handle->depth = depth;
    ++active_handle->generation;
    return split;
}

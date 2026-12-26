#include "HANDLES.H"

void last_handle_entry(void)
{
    struct handle_node *node;
    short depth = 0, slot;
    int width = 3;
    if (active_handle->status == 2)
        return;
    node = active_handle->root;
    if (node->flags & 4)
        width = 2;
    slot = node->count - width;
    active_handle->path[0].slot = slot;
    if (slot >= 0)
        while (depth < active_handle->max_depth) {
            node = fetch_handle_node(++depth, node->data[slot + 2]);
            slot = node->count - width;
            active_handle->path[depth].slot = slot;
        }
    active_handle->path[depth].slot = node->count;
    active_handle->depth = depth;
    active_handle->status = 2;
}

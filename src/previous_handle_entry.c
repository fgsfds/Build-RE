#include "HANDLES.H"

uint16 previous_handle_entry(void)
{
    short depth = active_handle->depth, slot;
    int width;
    struct handle_node *node = active_handle->current;
    if (active_handle->status == 8 || !node) {
end:
        first_handle_entry();
        return 1;
    }
    width = 3;
    if (node->flags & 4)
        width = 2;
    slot = active_handle->path[depth].slot - width;
descend:
    active_handle->path[depth].slot = slot;
    if (depth < active_handle->max_depth) {
        node = fetch_handle_node(++depth, node->data[slot + 2]);
        if (node->flags & 4)
            width = 2;
        slot = node->count - width;
        goto descend;
    }
    if (slot < 0) {
        do {
            if (!depth)
                goto end;
            --depth;
            slot = active_handle->path[depth].slot;
        } while (slot < 0);
        node = fetch_handle_node(depth, active_handle->path[depth].id);
    }
    active_handle->depth = depth;
    active_handle->status = 0;
    active_handle->key = node->data[slot];
    active_handle->value = node->data[slot + 1];
    if (!(node->flags & 4))
        active_handle->child = node->data[slot + 2];
    return 0;
}

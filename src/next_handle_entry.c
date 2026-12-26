#include "HANDLES.H"

uint16 next_handle_entry(void)
{
    short depth = active_handle->depth, slot;
    int width;
    struct handle_node *node = active_handle->current;
    if (active_handle->status == 8 || !node) {
end:
        last_handle_entry();
        return 1;
    }
    width = 3;
    slot = active_handle->path[depth].slot;
descend:
    if (depth < active_handle->max_depth) {
        node = fetch_handle_node(++depth, node->data[slot + 2]);
        if (node->flags & 4)
            width = 2;
        slot = -width;
        active_handle->path[depth].slot = slot;
        goto descend;
    }
    slot += 2;
climb:
    active_handle->path[depth].slot = slot;
    if (slot == node->count) {
        if (!depth)
            goto end;
        --depth;
        node = fetch_handle_node(depth, active_handle->path[depth].id);
        slot = active_handle->path[depth].slot;
        if (slot < 0)
            slot = 0;
        else if (slot < node->count)
            slot += 3;
        goto climb;
    }
    active_handle->depth = depth;
    active_handle->status = 0;
    active_handle->key = node->data[slot];
    active_handle->value = node->data[slot + 1];
    if (!(node->flags & 4))
        active_handle->child = node->data[slot + 2];
    return 0;
}

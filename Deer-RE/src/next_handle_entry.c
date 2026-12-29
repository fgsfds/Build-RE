#include "HANDLES.H"

/* A negative slot precedes the first key. Leaves store key/value pairs,
   while internal nodes also carry a child pointer. */
uint16 next_handle_entry(void)
{
    short depth = active_handle->depth, slot;
    int width;
    struct handle_node *node = active_handle->current;
    if (active_handle->status == 8 || !node) {
at_end:
        last_handle_entry();
        return 1;
    }
    width = 3;
    slot = active_handle->path[depth].slot;
    while (depth < active_handle->max_depth) {
        node = fetch_handle_node(++depth, node->data[slot + 2]);
        if (node->flags & 4)
            width = 2;
        slot = -width;
        active_handle->path[depth].slot = slot;
    }
    slot += 2;
    active_handle->path[depth].slot = slot;
    while (slot == node->count) {
        if (!depth)
            goto at_end;
        --depth;
        node = fetch_handle_node(depth, active_handle->path[depth].id);
        slot = active_handle->path[depth].slot;
        if (slot < 0)
            slot = 0;
        else if (slot < node->count)
            slot += 3;
        active_handle->path[depth].slot = slot;
    }
    active_handle->depth = depth;
    active_handle->status = 0;
    active_handle->key = node->data[slot];
    active_handle->value = node->data[slot + 1];
    if (!(node->flags & 4))
        active_handle->child = node->data[slot + 2];
    return 0;
}

uint16 previous_handle_entry(void)
{
    short depth = active_handle->depth, slot;
    int width;
    struct handle_node *node = active_handle->current;
    if (active_handle->status == 8 || !node) {
at_start:
        first_handle_entry();
        return 1;
    }
    width = 3;
    if (node->flags & 4)
        width = 2;
    slot = active_handle->path[depth].slot - width;
    active_handle->path[depth].slot = slot;
    while (depth < active_handle->max_depth) {
        node = fetch_handle_node(++depth, node->data[slot + 2]);
        if (node->flags & 4)
            width = 2;
        slot = node->count - width;
        active_handle->path[depth].slot = slot;
    }
    if (slot < 0) {
        do {
            if (!depth)
                goto at_start;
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

void first_handle_entry(void)
{
    struct handle_node *node;
    short depth;
    int width;
    if (active_handle->status == 1)
        return;
    node = active_handle->root;
    depth = 0;
    width = 3;
    if (node->flags & 4)
        width = 2;
    active_handle->path[0].slot = -width;
    while (depth < active_handle->max_depth) {
        node = fetch_handle_node(++depth, node->left);
        if (node->flags & 4)
            width = 2;
        active_handle->path[depth].slot = -width;
    }
    active_handle->depth = depth;
    active_handle->status = 1;
}

void last_handle_entry(void)
{
    struct handle_node *node;
    short depth, slot;
    short width;
    if (active_handle->status == 2)
        return;
    node = active_handle->root;
    depth = 0;
    width = 3;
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

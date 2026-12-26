#include "HANDLES.H"

short find_handle_entry(struct handle_record *key)
{
    struct handle_node *node = active_handle->root;
    int width = 3;
    short depth, limit, slot, previous, result;
    if (active_handle->status == 0 && active_handle->compare(key, active_handle) == 0)
        return 0;
    if (active_handle->status == 8) {
        active_handle->current = node;
        return 1;
    }
    if (node->count == 0) {
        active_handle->status = 8;
        active_handle->path[0].slot = -2;
        active_handle->current = node;
        return 1;
    }
    depth = 0;
    active_handle->status = 4;
    for (;;) {
        if (node->flags & 4)
            width = 2;
        limit = node->count;
        slot = (short)(((int)limit / (short)width >> 1) * (short)width);
        result = active_handle->compare(key, &node->data[slot]);
        if (result == 0)
            previous = slot;
        else {
            if (result < 0) {
                previous = -width;
                limit = slot;
                slot = 0;
            } else {
                previous = slot;
                slot += width;
            }
            while (slot < limit) {
                result = active_handle->compare(key, &node->data[slot]);
                if (result <= 0) {
                    if (result == 0)
                        previous = slot;
                    break;
                }
                previous = slot;
                slot += width;
            }
        }
        active_handle->path[depth].slot = previous;
        if (result == 0) {
            active_handle->status = result;
            active_handle->key = node->data[previous];
            active_handle->value = node->data[previous + 1];
            if (!(node->flags & 4))
                active_handle->child = node->data[previous + 2];
            break;
        }
        if (node->flags & 4) {
            if (previous >= 0 && previous < node->count) {
                active_handle->status = 0;
                active_handle->key = node->data[previous];
                active_handle->value = node->data[previous + 1];
            }
            break;
        }
        node = fetch_handle_node(++depth, node->data[previous + 2]);
    }
    active_handle->depth = depth;
    active_handle->current = node;
    return result;
}

#include "HANDLES.H"

short find_handle_entry(struct handle_record *key)
{
    struct handle_node *node = active_handle->root;
    short slot, previous, result;
    short width = 3;
    short limit;
    short depth;
    if (active_handle->status == 0) {
        result = active_handle->compare(key, active_handle);
        if (!result)
            return result;
    } else if (active_handle->status == 8) {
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
        /* Search the half containing the key, keeping the preceding slot. */
        slot = ((limit / width) >> 1) * width;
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
            for (; slot < limit; slot += width) {
                result = active_handle->compare(key, &node->data[slot]);
                if (result <= 0) {
                    if (!result)
                        previous = slot;
                    break;
                }
                previous = slot;
            }
        }
        active_handle->path[depth].slot = previous;
        if (!result) {
            active_handle->status = 0;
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

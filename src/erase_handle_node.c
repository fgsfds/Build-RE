#include "HANDLES.H"

void erase_handle_node(void)
{
    short depth = active_handle->depth, slot = active_handle->path[depth].slot, width = 2,
          count, sibling_count, parent_slot, sibling_slot, last;
    struct handle_node *node = active_handle->current, *successor, *parent, *sibling;
    uint32 id, child;
    if (!(node->flags & 4)) {
        child = active_handle->child;
        for (;;) {
            successor = fetch_handle_node(++depth, child);
            active_handle->path[depth].slot = -3;
            if (successor->flags & 4)
                break;
            child = successor->left;
        }
        active_handle->path[depth].slot = 0;
        node->data[slot] = successor->data[0];
        node->data[slot + 1] = successor->data[1];
    }
remove:
    node = fetch_handle_node(depth, active_handle->path[depth].id);
    if (!(node->flags & 4))
        width = 3;
    remove_handle_words(node, active_handle->path[depth].slot, width);
    count = node->count;
    if (node->flags & 2) {
        if (!count && active_handle->max_depth)
            shrink_handle_root();
        goto done;
    }
    if (count > 30)
        goto done;
    id = active_handle->path[depth].id;
    --depth;
    parent = fetch_handle_node(depth, active_handle->path[depth].id);
    width = 3;
    parent_slot = active_handle->path[depth].slot;
    sibling_slot = parent_slot + 3;
    active_handle->path[depth].slot = sibling_slot;
    if (sibling_slot < parent->count) {
        active_handle->key = parent->data[sibling_slot];
        active_handle->value = parent->data[sibling_slot + 1];
        active_handle->child = parent->data[sibling_slot + 2];
        ++depth;
        if (depth == active_handle->max_depth)
            width = 2;
        sibling = fetch_handle_node(depth, parent->data[sibling_slot + 2]);
        active_handle->path[depth].id = id;
        sibling_count = sibling->count;
        if (count + sibling_count > 54 && sibling_count <= count + width)
            goto done;
        node->data[count] = active_handle->key;
        node->data[count + 1] = active_handle->value;
        if (!(node->flags & 4))
            node->data[count + 2] = sibling->left;
        count += width;
        node->count = count;
        if (count + sibling_count <= 54 + width) {
            merge_handle_nodes(node, sibling);
            --depth;
            goto remove;
        }
        active_handle->key = sibling->data[0];
        active_handle->value = sibling->data[1];
        if (!(sibling->flags & 4)) {
            active_handle->child = sibling->data[2];
            sibling->left = active_handle->child;
        }
        remove_handle_words(sibling, 0, width);
        --depth;
    } else {
        active_handle->key = parent->data[parent_slot];
        active_handle->value = parent->data[parent_slot + 1];
        active_handle->child = parent->data[parent_slot + 2];
        sibling_slot = parent_slot - 3;
        active_handle->path[depth].slot = sibling_slot;
        ++depth;
        if (depth == active_handle->max_depth)
            width = 2;
        sibling = fetch_handle_node(depth, parent->data[sibling_slot + 2]);
        active_handle->path[depth].id = id;
        sibling_count = sibling->count;
        last = sibling_count - width;
        active_handle->path[depth].slot = last;
        if (count + sibling_count > 54 && sibling_count <= count + width)
            goto done;
        active_handle->path[depth].slot = 0;
        if (!(node->flags & 4))
            active_handle->child = node->left;
        insert_handle_words(node, 0, width);
        count += width;
        if (count + sibling_count <= 54 + width) {
            merge_handle_nodes(sibling, node);
            --depth;
            active_handle->path[depth].slot = parent_slot;
            goto remove;
        }
        active_handle->key = sibling->data[last];
        active_handle->value = sibling->data[last + 1];
        if (width == 3) {
            active_handle->child = sibling->data[last + 2];
            node->left = active_handle->child;
        }
        sibling->count = last;
        sibling_slot = parent_slot;
        --depth;
        active_handle->path[depth].slot = parent_slot;
    }
    parent = fetch_handle_node(depth, active_handle->path[depth].id);
    parent->data[sibling_slot] = active_handle->key;
    parent->data[sibling_slot + 1] = active_handle->value;
done:
    active_handle->depth = depth;
    --active_handle->generation;
}

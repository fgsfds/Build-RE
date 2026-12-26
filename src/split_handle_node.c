#include "HANDLES.H"

void split_handle_node(struct handle_node *node, short slot, short depth)
{
    short pivot = 30, width = 3;
    uint32 key, value, left = 0;
    struct handle_node *right;
    if (node->flags & 4)
        width = 2;
    right = allocate_handle_node();
    if (pivot > slot) {
        pivot -= width * 2;
        if (node->flags & 4)
            pivot -= width;
    }
    if (pivot == slot) {
        key = active_handle->key;
        value = active_handle->value;
        if (!(node->flags & 4))
            left = active_handle->child;
    } else {
        key = node->data[pivot];
        value = node->data[pivot + 1];
        if (!(node->flags & 4))
            left = node->data[pivot + 2];
        remove_handle_words(node, pivot, width);
    }
    handle_copy_memory(right->data, node->data + pivot, (node->count - pivot) * 4);
    if (!(node->flags & 4))
        right->left = left;
    right->count = node->count - pivot;
    node->count = pivot;
    right->flags = node->flags;
    if (node->flags & 2)
        right->flags &= ~2;
    if (pivot < slot) {
        slot -= width;
        insert_handle_words(right, slot - pivot, width);
        if (depth)
            active_handle->path[depth].id = (uint32)right;
        active_handle->path[depth].slot -= pivot;
    } else if (pivot > slot)
        insert_handle_words(node, slot, width);
    active_handle->key = key;
    active_handle->value = value;
    active_handle->child = (uint32)right;
}

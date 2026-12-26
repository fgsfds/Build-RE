#include "HANDLES.H"

void merge_handle_nodes(struct handle_node *left, struct handle_node *right)
{
    handle_copy_memory(left->data + left->count, right->data, right->count * 4);
    left->count += right->count;
    release_handle_node(right);
}

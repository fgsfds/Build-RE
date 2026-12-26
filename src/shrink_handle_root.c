#include "HANDLES.H"

void shrink_handle_root(void)
{
    struct handle_node *root = active_handle->root, *child = fetch_handle_node(1, root->left);
    root->count = child->count;
    root->left = child->left;
    handle_copy_memory(root->data, child->data, 228);
    if (--active_handle->max_depth == 0)
        root->flags |= 4;
    release_handle_node(child);
}

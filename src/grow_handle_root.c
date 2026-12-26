#include "HANDLES.H"

void grow_handle_root(void)
{
    struct handle_node *root = active_handle->root, *copy;
    if ((unsigned)(int)(++active_handle->max_depth) >= 7)
        restore_handle_context(active_handle->context, 5);
    active_handle->current = root;
    copy = allocate_handle_node();
    if (root->flags & 4) {
        copy->flags |= 4;
        root->flags &= ~4;
    }
    root->flags |= 2;
    copy->count = root->count;
    copy->left = root->left;
    handle_copy_memory(copy->data, root->data, 228);
    shift_handle_path();
    root->left = (uint32)copy;
    root->data[0] = active_handle->key;
    root->data[1] = active_handle->value;
    root->data[2] = active_handle->child;
    root->count = 3;
    active_handle->path[0].slot = 0;
}

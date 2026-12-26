#include "HANDLES.H"

void first_handle_entry(void)
{
    struct handle_node *node;
    short depth = 0;
    int width = 3;
    if (active_handle->status == 1)
        return;
    node = active_handle->root;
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

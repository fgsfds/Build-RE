#include "HANDLES.H"

uint16 insert_handle_entry(struct handle_store *handle, struct handle_record *record)
{
    short status;
    active_handle = handle;
    status = save_handle_context(active_handle->context);
    if (status)
        return status;
    if (!find_handle_entry(record))
        return 1;
    active_handle->key = record->key;
    active_handle->child = 0;
    active_handle->value = store_handle_record(record->value);
    if (insert_handle_node()) {
        active_handle->status = 4;
        find_handle_entry(record);
    }
    return 0;
}

short insert_handle_node(void)
{
    short depth = active_handle->depth, split = 0, width, slot;
    struct handle_node *node = active_handle->current;
    /* Start at a leaf. A split can carry the insertion into a parent. */
    width = 2;
    if (!(active_handle->flags76 & 2) && node->count > 54 && (active_handle->flags & 0x800))
        restore_handle_context(active_handle->context, 3);
    for (;;) {
        if (!(node->flags & 4))
            width = 3;
        slot = active_handle->path[depth].slot + width;
        active_handle->path[depth].slot = slot;
        if (node->count <= 54) {
            insert_handle_words(node, slot, width);
            active_handle->status = 0;
            break;
        }
        split = 1;
        split_handle_node(node, slot, depth);
        --depth;
        if (depth < 0) {
            grow_handle_root();
            depth = 0;
            break;
        }
        node = fetch_handle_node(depth, active_handle->path[depth].id);
    }
    active_handle->depth = depth;
    ++active_handle->generation;
    return split;
}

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

void shift_handle_path(void)
{
    short destination = active_handle->max_depth, source = destination - 1;
    for (; destination; --source, --destination) {
        active_handle->path[destination].id = active_handle->path[source].id;
        active_handle->path[destination].slot = active_handle->path[source].slot;
    }
}

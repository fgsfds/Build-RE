#include "HANDLES.H"

uint16 erase_handle_entry(struct handle_store *handle, struct handle_record *record)
{
    active_handle = handle;
    if (find_handle_entry(record))
        return 1;
    if (record->flags & 1)
        load_handle_record((void *)record->value, active_handle->value);
    release_handle_record(active_handle->value);
    erase_handle_node();
    active_handle->status = 4;
    find_handle_entry(record);
    return 0;
}

/* shrink_handle_root jumps to the last six bytes of erase_handle_node.
 * These register constraints emit no instructions. Both path offsets and
 * merge limits travel in EDX. The left merge widens the depth in EAX. */
int in_eax(int);
#pragma aux in_eax = parm nomemory [eax] value [eax] modify exact [];
int in_edx(int);
#pragma aux in_edx = parm nomemory [edx] value [edx] modify exact [];

#define PATH_ENTRY(store, offset) ((struct handle_path *)((char *)(store)->path + (offset)))

void erase_handle_node(void)
{
    /* Declarations in this order preserve the six short spill slots. */
    struct handle_node *other;
    short count;
    short width;
    short parent_slot;
    short right_count;
    uint32 id;
    struct handle_node *node;
    short slot;
    short left_count;
    short sibling_slot;
    short depth;
    uint32 child;

    depth = active_handle->depth;
    node = active_handle->current;
    width = 2;
    slot = active_handle->path[depth].slot;

    /* Replace an internal key with the first key in its right subtree. */
    if (!(node->flags & 4)) {
        child = active_handle->child;
        for (;;) {
            other = fetch_handle_node(++depth, child);
            active_handle->path[depth].slot = -3;
            if (other->flags & 4)
                break;
            child = other->left;
        }
        active_handle->path[depth].slot = 0;
        node->data[slot] = other->data[0];
        node->data[slot + 1] = other->data[1];
    }

remove:
    {
        int level = depth;
        int position = in_edx(level * (int)sizeof(struct handle_path));
        struct handle_store *tree = active_handle;
        child = PATH_ENTRY(tree, position)->id;
        node = fetch_handle_node(depth, child);
    }
    if (!(node->flags & 4))
        width = 3;
    /* The removal slot and right sibling count share one temporary. */
    right_count = active_handle->path[depth].slot;
    remove_handle_words(node, right_count, width);
    count = node->count;
    if (node->flags & 2) {
        if (!count && active_handle->max_depth)
            shrink_handle_root();
        goto done;
    }
    if (count > 30)
        goto done;

    /* Save the child ID before fetching the parent. Prefer the right sibling. */
    id = active_handle->path[depth].id;
    --depth;
    child = active_handle->path[depth].id;
    other = fetch_handle_node(depth, child);
    width = 3;
    parent_slot = active_handle->path[depth].slot;
    sibling_slot = parent_slot + 3;
    active_handle->path[depth].slot = sibling_slot;
    if (sibling_slot < other->count) {
        active_handle->key = other->data[sibling_slot];
        active_handle->value = other->data[sibling_slot + 1];
        active_handle->child = other->data[sibling_slot + 2];
        ++depth;
        if (depth == active_handle->max_depth)
            width = 2;
        other = fetch_handle_node(depth, other->data[sibling_slot + 2]);
        active_handle->path[depth].id = id;
        right_count = other->count;
        if (count + right_count > 54 && right_count <= count + width)
            goto done;
        node->data[count] = active_handle->key;
        node->data[count + 1] = active_handle->value;
        if (!(node->flags & 4))
            node->data[count + 2] = other->left;
        count += width;
        node->count = count;
        /* A full merge also removes the separator from the parent. */
        if (in_edx(54 + width) >= count + right_count) {
            merge_handle_nodes(node, other);
            --depth;
            goto remove;
        }
        active_handle->key = other->data[0];
        active_handle->value = other->data[1];
        if (!(other->flags & 4)) {
            active_handle->child = other->data[2];
            other->left = active_handle->child;
        }
        remove_handle_words(other, 0, width);
        --depth;
    } else {
        /* The last child can borrow or merge only on its left. */
        active_handle->key = other->data[parent_slot];
        active_handle->value = other->data[parent_slot + 1];
        active_handle->child = other->data[parent_slot + 2];
        sibling_slot = parent_slot - 3;
        active_handle->path[depth].slot = sibling_slot;
        ++depth;
        if (depth == active_handle->max_depth)
            width = 2;
        other = fetch_handle_node(depth, other->data[sibling_slot + 2]);
        active_handle->path[depth].id = id;
        left_count = other->count;
        sibling_slot = left_count - width;
        active_handle->path[depth].slot = sibling_slot;
        if (count + left_count > 54 && left_count <= count + width)
            goto done;
        active_handle->path[depth].slot = 0;
        if (!(node->flags & 4))
            active_handle->child = node->left;
        insert_handle_words(node, 0, width);
        count += width;
        if (in_edx(54 + width) >= count + left_count) {
            merge_handle_nodes(other, node);
            --depth;
            {
                int level = in_eax(depth);
                int position = in_edx(level * (int)sizeof(struct handle_path));
                struct handle_store *tree = active_handle;
                PATH_ENTRY(tree, position)->slot = parent_slot;
            }
            goto remove;
        }
        active_handle->key = other->data[sibling_slot];
        active_handle->value = other->data[sibling_slot + 1];
        if (width == 3) {
            active_handle->child = other->data[sibling_slot + 2];
            node->left = active_handle->child;
        }
        other->count = sibling_slot;
        sibling_slot = parent_slot;
        --depth;
        active_handle->path[depth].slot = parent_slot;
    }
    {
        id = active_handle->path[depth].id;
        other = fetch_handle_node(depth, id);
    }
    other->data[sibling_slot] = active_handle->key;
    other->data[sibling_slot + 1] = active_handle->value;

done:
    active_handle->depth = depth;
    --active_handle->generation;
}

void merge_handle_nodes(struct handle_node *left, struct handle_node *right)
{
    handle_copy_memory(left->data + left->count, right->data, right->count * 4);
    left->count += right->count;
    release_handle_node(right);
}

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

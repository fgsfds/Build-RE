#include "HANDLES.H"

void configure_handle_nodes(uint16 ignored)
{
    struct handle_node *node;
    active_handle->next_node = 320;
    allocate_handle_node_block();
    ++((struct node_block *)active_handle->node_blocks)->count;
    node = &((struct node_block *)active_handle->node_blocks)->nodes[0];
    active_handle->root = node;
    node->flags |= 2;
    node->id = 64;
    active_handle->path[0].id = (uint32)node;
    active_handle->free_node = node->left;
    active_handle->reserve_node = allocate_handle_memory(2048);
    if (!active_handle->reserve_node)
        restore_handle_context(active_handle->context, 4);
    active_handle->spare74 = -1;
    if (!active_handle->max_depth)
        node->flags |= 4;
}

void release_handle_nodes(void)
{
    struct node_block *block = active_handle->node_blocks, *next;
    if (block)
        do {
            next = block->next;
            release_handle_memory(block);
            block = next;
        } while (block != active_handle->node_blocks);
    if (active_handle->reserve_node)
        release_handle_memory(active_handle->reserve_node);
}

struct handle_node *allocate_handle_node(void)
{
    struct handle_node *node;
    ++active_handle->operations;
    node = (struct handle_node *)active_handle->free_node;
    if (!node) {
        allocate_handle_node_block();
        node = &((struct node_block *)active_handle->node_blocks)->nodes[0];
    } else
        active_handle->node_blocks = NODE_OWNER(node);
    ++((struct node_block *)active_handle->node_blocks)->count;
    active_handle->free_node = node->left;
    node->left = 0;
    node->flags = 0;
    return node;
}

void release_handle_node(struct handle_node *node)
{
    node->count = 0;
    node->flags = 0;
    active_handle->node_blocks = NODE_OWNER(node);
    if (--((struct node_block *)active_handle->node_blocks)->count == 0)
        release_handle_node_block();
    else {
        node->left = active_handle->free_node;
        active_handle->free_node = (uint32)node;
    }
    if (--active_handle->operations == 0) {
        active_handle->free_node = 0;
        active_handle->next_node = 320;
    }
}

/* Unlink the block and remove its nodes from the free list before reuse. */
void release_handle_node_block(void)
{
    struct node_block *block = active_handle->node_blocks, *previous = block->previous,
                      *next = block->next;
    struct handle_node *node, *cursor;
    uint16 i;
    previous->next = next;
    next->previous = previous;
    if (block == previous)
        active_handle->node_blocks = 0;
    else
        active_handle->node_blocks = previous;
    node = &block->nodes[0];
    i = 0;
    while (i < 8) {
        cursor = (struct handle_node *)active_handle->free_node;
        if (cursor == node)
            active_handle->free_node = node->left;
        else
            while (cursor) {
                if (FREE_NODE(cursor) == node) {
                    cursor->left = node->left;
                    break;
                }
                cursor = FREE_NODE(cursor);
            }
        ++i;
        ++node;
    }
    if (!active_handle->reserve_node) {
        handle_clear_memory(block, 0, 2048);
        active_handle->reserve_node = block;
        active_handle->flags &= ~0x800;
    } else
        release_handle_memory(block);
}

struct handle_node *fetch_handle_node(short depth, uint32 id)
{
    struct handle_node *node;
    node = depth == 0 ? active_handle->root : (struct handle_node *)id;
    active_handle->path[depth].id = id;
    return active_handle->current = node;
}

void allocate_handle_node_block(void)
{
    struct node_block *block = allocate_handle_memory(2048), *current;
    struct handle_node *node;
    uint32 id;
    uint16 i;
    if (!block) {
        block = active_handle->reserve_node;
        if (!block)
            restore_handle_context(active_handle->context, 4);
        active_handle->reserve_node = 0;
        active_handle->flags |= 0x800;
    }
    current = active_handle->node_blocks;
    active_handle->node_blocks = block;
    if (!current) {
        block->next = block;
        block->previous = block;
    } else {
        block->previous = current;
        block->next = current->next;
        current->next->previous = block;
        current->next = block;
    }
    node = &block->nodes[0];
    id = active_handle->next_node;
    i = 0;
    active_handle->next_node = id + 2048;
    do {
        node->id = id;
        NODE_OWNER(node) = block;
        node->left = (uint32)(node + 1);
        id += 256;
        ++i;
        ++node;
    } while (i < 8);
    (--node)->left = 0;
}

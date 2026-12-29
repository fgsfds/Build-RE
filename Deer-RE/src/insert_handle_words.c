#include "HANDLES.H"

void insert_handle_words(struct handle_node *node, short slot, short width)
{
    enum { WORD_SIZE = sizeof(uint32), DATA_OFFSET = sizeof(*node) - sizeof(node->data) };
    short remaining = node->count;
    unsigned char *destination, *source;

    /* At slot zero the final decrement reaches the left child word.
     * Keep both byte cursors inside the complete node. */
    if (remaining != slot) {
        destination = (unsigned char *)node + DATA_OFFSET + (remaining + width - 1) * WORD_SIZE;
        source = destination - width * WORD_SIZE;
        remaining -= slot;
        while (remaining--) {
            *(uint32 *)destination = *(uint32 *)source;
            source -= WORD_SIZE;
            destination -= WORD_SIZE;
        }
    }
    node->data[slot] = active_handle->key;
    node->data[slot + 1] = active_handle->value;
    if (!(node->flags & 4))
        node->data[slot + 2] = active_handle->child;
    node->count += width;
}

void remove_handle_words(struct handle_node *node, short slot, short width)
{
    short remaining;
    uint32 *destination, *source;
    remaining = node->count;
    remaining -= width;
    node->count = remaining;
    if (remaining != slot) {
        destination = node->data + slot;
        source = destination + width;
        remaining -= slot;
        while (remaining--) {
            *destination++ = *source++;
        }
    }
}

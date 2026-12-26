#include "HANDLES.H"

void insert_handle_words(struct handle_node *node, short slot, short width)
{
    short remaining = node->count;
    uint32 *destination, *source;
    if (remaining != slot) {
        destination = node->data + (remaining + width - 1);
        source = destination - width;
        remaining -= slot;
        while (remaining--) {
            *destination-- = *source--;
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

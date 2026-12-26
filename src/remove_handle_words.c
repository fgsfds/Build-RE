#include "HANDLES.H"

void remove_handle_words(struct handle_node *node, short slot, short width)
{
    short remaining;
    uint32 *destination, *source;
    node->count -= width;
    remaining = node->count;
    if (remaining != slot) {
        destination = node->data + slot;
        source = destination + width;
        remaining -= slot;
        while (--remaining != -1) {
            *destination = *source;
            source++;
            destination++;
        }
    }
}

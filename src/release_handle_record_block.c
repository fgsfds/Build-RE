#include "HANDLES.H"

void release_handle_record_block(void)
{
    struct record_block *block = active_handle->record_blocks, *previous, *next;
    if (--active_handle->spare94 == 0) {
        active_handle->record_blocks = 0;
        active_handle->record_free = 0;
        active_handle->record_low = 0;
        active_handle->record_high = active_handle->record_low;
    } else {
        previous = block->previous;
        next = block->next;
        previous->next = next;
        next->previous = previous;
        active_handle->record_blocks = previous;
        previous = active_handle->record_free;
        if (previous == block)
            active_handle->record_free = block->free_next;
        else
            while (previous) {
                if (previous->free_next == block) {
                    previous->free_next = block->free_next;
                    break;
                }
                previous = previous->free_next;
            }
        if (block == active_handle->record_high)
            active_handle->record_high = block->previous;
        else if (block == active_handle->record_low)
            active_handle->record_low = block->next;
    }
    if (!active_handle->record_reserve) {
        handle_clear_memory(block, 0, 2048);
        active_handle->record_reserve = block;
        active_handle->flags &= ~0x400;
    } else
        release_handle_memory(block);
}

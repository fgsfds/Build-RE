#include "HANDLES.H"

struct record_block *allocate_handle_record_block(void)
{
    struct record_block *block, *previous;
    if (active_handle->flags & 0x400)
        handle_record_allocation_error(active_handle->context);
    block = allocate_handle_memory(2048);
    if (!block) {
        block = active_handle->record_reserve;
        active_handle->record_reserve = 0;
        active_handle->flags |= 0x400;
    }
    active_handle->record_free = block;
    block->free_next = 0;
    block->free_offset = 16;
    block->next_offset = active_handle->record_size + 16;
    if (!active_handle->record_blocks) {
        block->next = block;
        block->previous = block;
        active_handle->record_low = block;
        active_handle->record_high = block;
    } else {
        if ((uint32)block > (uint32)active_handle->record_high) {
            previous = active_handle->record_high;
            active_handle->record_high = block;
        } else if ((uint32)block < (uint32)active_handle->record_low) {
            previous = active_handle->record_high;
            active_handle->record_low = block;
        } else {
            previous = active_handle->record_blocks;
            if ((uint32)block < (uint32)previous) {
                do {
                    previous = previous->previous;
                } while ((uint32)previous > (uint32)block);
            } else {
                while ((uint32)block > (uint32)previous->next)
                    previous = previous->next;
            }
        }
        block->previous = previous;
        block->next = previous->next;
        previous->next->previous = block;
        previous->next = block;
    }
    ++active_handle->spare94;
    active_handle->record_blocks = block;
    return block;
}

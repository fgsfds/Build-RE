#include "HANDLES.H"

void release_handle_record(uint32 record)
{
    uint16 offset = locate_handle_record(record);
    struct record_block *block = active_handle->record_blocks;
    if (--block->count == 0)
        release_handle_record_block();
    else {
        *(uint16 *)((char *)block + offset) = block->free_offset;
        block->free_offset = offset;
        if ((unsigned)block->count == (unsigned)active_handle->records_per_block - 1) {
            block->free_next = active_handle->record_free;
            active_handle->record_free = block;
        }
    }
}

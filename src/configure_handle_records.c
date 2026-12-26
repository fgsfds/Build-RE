#include "HANDLES.H"

void configure_handle_records(uint16 size)
{
    active_handle->record_reserve = allocate_handle_memory(2048);
    if (!active_handle->record_reserve)
        restore_handle_context(active_handle->context, 4);
    active_handle->sparea0 = -1;
    active_handle->record_origin = 64;
    active_handle->record_size = size;
    active_handle->records_per_block = 2024 / (unsigned)size;
}

void release_handle_records(void)
{
    struct record_block *block = active_handle->record_blocks, *next;
    if (block)
        do {
            next = block->next;
            release_handle_memory(block);
            block = next;
        } while (block != active_handle->record_blocks);
    if (active_handle->record_reserve)
        release_handle_memory(active_handle->record_reserve);
}

uint32 store_handle_record(uint32 source)
{
    struct record_block *block;
    char *record;
    uint16 offset;
    if (!active_handle->record_free) {
        if (!(active_handle->flagsa2 & 2) && (active_handle->flags & 0x400))
            restore_handle_context(active_handle->context, 3);
        block = allocate_handle_record_block();
    } else {
        block = active_handle->record_free;
        if (block != active_handle->record_blocks)
            active_handle->record_blocks = block;
    }
    /* Released records store the next free offset in their first word. */
    offset = block->free_offset;
    if (!offset) {
        offset = block->next_offset;
        record = (char *)block + offset;
        block->next_offset = offset + active_handle->record_size;
    } else {
        record = (char *)block + offset;
        block->free_offset = *(uint16 *)record;
    }
    handle_copy_memory(record, (void *)source, active_handle->record_size);
    if (++block->count == active_handle->records_per_block) {
        active_handle->record_free = block->free_next;
        block->free_next = 0;
    }
    return (uint32)record;
}

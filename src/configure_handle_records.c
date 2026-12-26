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

struct record_block *allocate_handle_record_block(void)
{
    struct record_block *block, *previous;
    if (active_handle->flags & 0x400)
        restore_handle_context(active_handle->context, 4);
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
    /* Keep the circular list in address order for locate_handle_record. */
    if (!active_handle->record_blocks) {
        block->next = block;
        block->previous = block;
        active_handle->record_high = active_handle->record_low = block;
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

void load_handle_record(void *destination, uint32 record)
{
    uint16 offset = locate_handle_record(record);
    char *source = (char *)active_handle->record_blocks + offset;
    handle_copy_memory(destination, source, active_handle->record_size);
}

void replace_handle_record(const void *source, uint32 record)
{
    uint16 offset = locate_handle_record(record);
    char *destination = (char *)active_handle->record_blocks + offset;
    handle_copy_memory(destination, source, active_handle->record_size);
}

uint16 locate_handle_record(uint32 record)
{
    struct record_block *block = active_handle->record_blocks;
    if (active_handle->spare94 > 1) {
        if (record < (uint32)block) {
            do {
                block = block->previous;
            } while ((uint32)block > record);
        } else {
            while (record > (uint32)block->next) {
                if ((uint32)&block->previous > record)
                    break;
                block = block->next;
            }
        }
        if (block != active_handle->record_blocks)
            active_handle->record_blocks = block;
    }
    return record - (uint32)block;
}

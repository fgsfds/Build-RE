#include "HANDLES.H"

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

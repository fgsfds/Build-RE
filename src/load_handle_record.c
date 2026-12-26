#include "HANDLES.H"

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

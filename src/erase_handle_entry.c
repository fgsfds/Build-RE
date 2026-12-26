#include "HANDLES.H"

uint16 erase_handle_entry(struct handle_store *handle, struct handle_record *record)
{
    active_handle = handle;
    if (find_handle_entry(record))
        return 1;
    if (record->flags & 1)
        load_handle_record((void *)record->value, active_handle->value);
    release_handle_record(active_handle->value);
    erase_handle_node();
    active_handle->status = 4;
    find_handle_entry(record);
    return 0;
}

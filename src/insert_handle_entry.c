#include "HANDLES.H"

uint16 insert_handle_entry(struct handle_store *handle, struct handle_record *record)
{
    short status;
    active_handle = handle;
    status = save_handle_context(active_handle->context);
    if (status)
        return status;
    if (!find_handle_entry(record))
        return 1;
    active_handle->key = record->key;
    active_handle->child = 0;
    active_handle->value = store_handle_record(record->value);
    if (insert_handle_node()) {
        active_handle->status = 4;
        find_handle_entry(record);
    }
    return 0;
}

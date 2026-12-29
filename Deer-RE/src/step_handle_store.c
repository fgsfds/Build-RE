#include "HANDLES.H"

uint16 step_handle_store(struct handle_store *handle, struct handle_record *record)
{
    uint16 result;
    active_handle = handle;
    result = 2;
    if (!next_handle_entry()) {
        record->key = active_handle->key;
        if (record->flags & 1)
            copy_handle_record(record->value, active_handle->value);
        result = 0;
    }
    return result;
}

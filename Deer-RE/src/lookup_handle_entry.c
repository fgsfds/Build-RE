#include "HANDLES.H"

uint16 lookup_handle_entry(struct handle_store *handle, struct handle_record *record)
{
    uint16 result;
    active_handle = handle;
    if (!find_handle_entry(record)) {
        if (record->flags & 1)
            load_handle_record((void *)record->value, active_handle->value);
        result = 0;
        goto done;
    }
    result = 1;
    if (!(record->flags & 2)) {
        if (next_handle_entry())
            result = 2;
    } else if (active_handle->status != 0) {
        if (previous_handle_entry())
            result = 2;
    }
    if (active_handle->status == 0)
        record->key = active_handle->key;
done:
    return result;
}

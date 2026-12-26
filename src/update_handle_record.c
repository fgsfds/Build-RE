#include "HANDLES.H"

uint16 update_handle_record(struct handle_store *, struct handle_record *);
#pragma aux update_handle_record modify exact [eax edx]

uint16 update_handle_record(struct handle_store *handle, struct handle_record *record)
{
    uint16 result;
    active_handle = handle;
    result = 1;
    if (active_handle->status == 0 && active_handle->compare(record, active_handle) == 0) {
        copy_handle_record(record->value, active_handle->value);
        result = 0;
    }
    return result;
}

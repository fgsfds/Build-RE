#include "HANDLES.H"

uint16 update_handle_record(struct handle_store *, struct handle_record *);
#pragma aux update_handle_record modify exact[eax edx]

uint16 update_handle_record(struct handle_store *handle, struct handle_record *record)
{
    uint16 result = 1;
    active_handle = handle;
    if (handle->status == 0 && handle->compare(record, handle) == 0) {
        copy_handle_record(record->value, active_handle->value);
        result = 0;
    }
    return result;
}

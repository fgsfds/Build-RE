#include "HANDLES.H"

uint16 create_handle_store(uint32 ignored, uint16 flags, uint16 record_size,
                           compare_function *compare, uint16 pool_count)
{
    short status;
    active_handle = allocate_handle_memory(300);
    if (!active_handle)
        return 4;
    status = save_handle_context(active_handle->context);
    if (status)
        return status;
    active_handle->status = 8;
    active_handle->flags = (flags & 2) | 0x8000;
    if (active_handle->flags & 2)
        active_handle->compare = compare;
    else
        active_handle->compare = default_handle_compare;
    configure_handle_nodes(pool_count);
    configure_handle_records(record_size);
    return 0;
}

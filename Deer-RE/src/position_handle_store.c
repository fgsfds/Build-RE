#include "HANDLES.H"

uint16 position_handle_store(struct handle_store *handle, short direction)
{
    active_handle = handle;
    if (direction == 0)
        first_handle_entry();
    else
        last_handle_entry();
    return 0;
}

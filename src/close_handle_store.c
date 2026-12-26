#include "HANDLES.H"

uint16 close_handle_store(struct handle_store *handle)
{
    active_handle = handle;
    destroy_handle_store();
    return 0;
}

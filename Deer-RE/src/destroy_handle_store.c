/* Read the active store after releasing both pools. */
#define HANDLE_RELOAD_ACTIVE
#include "HANDLES.H"

void destroy_handle_store(void)
{
    release_handle_records();
    release_handle_nodes();
    release_handle_memory(active_handle);
    active_handle = 0;
}

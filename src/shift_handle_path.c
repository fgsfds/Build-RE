#include "HANDLES.H"

void shift_handle_path(void)
{
    int destination = active_handle->max_depth, source = destination - 1;
    struct handle_store *store;
    struct handle_path *from, *to;
    while ((short)destination) {
        store = active_handle;
        from = &store->path[(short)source];
        to = &store->path[(short)destination];
        to->id = from->id;
        to->slot = from->slot;
        --source;
        --destination;
    }
}

/* MemCheck uses the current store while shifting a node's key/value pairs. */
#include "HANDLES.H"

struct handle_store *active_handle = 0;

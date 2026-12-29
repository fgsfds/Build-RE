#include "HANDLES.H"

uint16 open_handle_store(struct handle_store **, uint32, uint16, uint16, compare_function *,
                         uint16);
#pragma aux open_handle_store modify exact[eax ebx ecx edx]

uint16 open_handle_store(struct handle_store **out, uint32 ignored, uint16 flags, uint16 size,
                         compare_function *compare, uint16 pool)
{
    if (create_handle_store(ignored, flags, size, compare, pool))
        return 4;
    first_handle_entry();
    *out = active_handle;
    return 0;
}

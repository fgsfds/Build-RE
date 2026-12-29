#include "HANDLES.H"

uint32 mark_handle_store(uint16 *value)
{
    *value = 0x8000;
    return 0;
}

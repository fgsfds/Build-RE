#include "HANDLES.H"

void mc_free_forward(uint32 address);
#pragma aux mc_free_forward modify exact [eax]

void release_handle_memory(void *pointer)
{
    if (pointer)
        mc_free_forward((uint32)pointer);
}

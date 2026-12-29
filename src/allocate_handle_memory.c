#include "HANDLES.H"

uint32 mc_calloc16(uint16 count, uint16 size);
#pragma aux mc_calloc16 modify exact [eax edx]

void *allocate_handle_memory(uint16 size)
{
    return (void *)mc_calloc16(1, size);
}

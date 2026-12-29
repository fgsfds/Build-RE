#include "MCRUN.H"
#include "MCDEBUG.H"

uint32 mc_allocate(uint32 size);
#pragma aux mc_allocate modify exact [eax]

void *debug_allocate(unsigned long size, const char *file, uint32 line)
{
    mc_set_source(file, line);
    return (void *)mc_allocate(size);
}

#include "MCRUN.H"
#include "MCDEBUG.H"

void mc_free(uint32 address);
#pragma aux mc_free modify exact [eax]

void debug_free(void *pointer, const char *file, uint32 line)
{
    mc_set_source(file, line);
    mc_free((uint32)pointer);
}

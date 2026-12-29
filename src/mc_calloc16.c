/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
#include "MCRUN.H"

uint32 mc_calloc(uint32 count, uint32 size);
#pragma aux mc_calloc modify exact [eax edx]

uint32 mc_calloc16(uint16 count, uint16 size)
{
    return mc_calloc(count, size);
}

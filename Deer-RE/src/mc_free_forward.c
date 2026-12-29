/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
#include "MCRUN.H"

void mc_free(uint32);
#pragma aux mc_free modify exact [eax]

void mc_free_forward(uint32 pointer)
{
    mc_free(pointer);
}

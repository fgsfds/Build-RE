/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
#include "MCBLOCK.H"

uint32 __pascal mc_is_free_operation(uint8);
#pragma aux (__pascal) mc_is_free_operation modify exact [eax]

uint32 __pascal mc_is_free_operation(uint8 operation)
{
    return operation == 0x0f || operation == 0x1c || operation == 0x5c || operation == 0x5e;
}

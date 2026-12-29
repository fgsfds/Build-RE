/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCBLOCK.H"

uint32 __pascal mc_uses_guards(uint8);
#pragma aux (__pascal) mc_uses_guards modify exact [eax]

uint32 __pascal mc_uses_guards(uint8 operation)
{
    if (operation >= 4 && (operation <= 5 || (operation >= 0x56 && operation <= 0x59)))
        return 0;
    return 1;
}

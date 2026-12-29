/* Restored from the pinned MemCheck settings/logging instructions; see docs/RDH.md. */
#include "MCRUN.H"

uint8 __pascal mc_log_autoflush(uint8);
#pragma aux (__pascal) mc_log_autoflush value [al] modify exact [eax]

uint8 __pascal mc_log_autoflush(uint8 enable)
{
    uint8 previous = (mc_flags1 & 32) != 0;

    if (enable)
        mc_flags1 |= 32;
    else
        mc_flags1 &= ~32;
    return previous;
}

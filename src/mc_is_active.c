/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCRUN.H"

uint8 mc_is_active(void);
#pragma aux mc_is_active value [al] modify exact [eax]

uint8 mc_is_active(void)
{
    int allowed;
    return mc_enabled && mc_depth == 1 &&
           (allowed = !(mc_flags1 & 4) || mc_suppressed);
}

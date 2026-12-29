/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCRUN.H"

uint8 mc_is_nested(void);
#pragma aux mc_is_nested value [al] modify exact [eax]

uint8 mc_is_nested(void)
{
    return mc_enabled && mc_depth > 1;
}

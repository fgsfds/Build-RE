/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
#include "MCSTATE.H"

uint32 mc_logging_enabled(void);
#pragma aux mc_logging_enabled modify exact [eax]

uint32 mc_logging_enabled(void)
{
    return mc_enabled != 0;
}

uint32 mc_is_suppressed(void);
#pragma aux mc_is_suppressed modify exact [eax]

uint32 mc_is_suppressed(void)
{
    return mc_suppressed;
}

/* Reuse the boolean conversion at mc_logging_enabled + 7. */
uint32 mc_has_severity(void);
#pragma aux mc_has_severity modify exact [eax]

uint32 mc_has_severity(void)
{
    return mc_severity != 0;
}

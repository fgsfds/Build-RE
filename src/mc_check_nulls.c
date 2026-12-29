/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCNULL.H"

uint32 mc_message_active(void);
#pragma aux mc_message_active modify exact [eax]
uint32 mc_heap_trace(void);
#pragma aux mc_heap_trace modify exact [eax]

uint32 mc_check_nulls(void)
{
    uint32 result = 0;

    mc_enter(8);
    if (mc_enabled && !mc_message_active())
        result = mc_heap_trace();
    mc_leave();
    return result;
}

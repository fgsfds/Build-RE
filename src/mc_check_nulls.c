/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCNULL.H"

uint32 mc_heap_is_empty(void);
#pragma aux mc_heap_is_empty modify exact [eax]
uint32 mc_heap_trace(void);
#pragma aux mc_heap_trace modify exact [eax]

uint32 mc_check_nulls(void)
{
    uint32 result = 0;

    mc_enter(8);
    if (mc_enabled && !mc_heap_is_empty())
        result = mc_heap_trace();
    mc_leave();
    return result;
}

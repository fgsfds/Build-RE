/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
#include "MCBLOCK.H"

uint32 __pascal mc_reportable_record(struct mc_allocation *);
#pragma aux (__pascal) mc_reportable_record modify exact [eax edx ebx]

uint32 __pascal mc_reportable_record(struct mc_allocation *record)
{
    uint32 result = 1;

    if (record->tag < 6 && record->size - 2 * mc_guard_width == 8)
        result = 0;
    return result;
}

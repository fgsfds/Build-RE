/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCALLOC.H"

uint8 mc_is_checking(void);
#pragma aux mc_is_checking value [al] modify exact [eax]
uint32 mc_raw_size(uint32);
#pragma aux mc_raw_size modify exact [eax]
uint32 mc_allocation_size(uint32);
#pragma aux mc_allocation_size modify exact [eax]

uint32 mc_allocation_size(uint32 pointer)
{
    struct mc_allocation record;
    uint32 result = 0;

    mc_enter(78);
    if (!mc_is_checking())
        result = mc_raw_size(pointer);
    else if (mc_lookup_allocation(pointer, 78, &record) == 1)
        result = record.size;
    mc_leave();
    return result;
}

/* Restored from the pinned MemCheck runtime in RDH.EXE. */
#include "mcalloc.h"

uint32 mc_raw_compat_realloc(uint32, uint32);
#pragma aux mc_raw_compat_realloc modify exact [eax edx]

uint32 mc_realloc_compat(uint32 pointer, uint32 size);
#pragma aux mc_realloc_compat modify exact [eax edx]

uint32 mc_realloc_compat(uint32 pointer, uint32 size)
{
    uint32 total, result = 0;
    struct mc_allocation record;
    uint8 failed = 0;
    mc_enter(0x4b);
    if (!mc_is_active())
        result = mc_raw_compat_realloc(pointer, size);
    else {
        ++mc_allocation_sequence;
        total = 2 * mc_guard_width + size;
        if (total > (uint32)-33)
            failed = 1;
        /* Untracked/foreign pointers keep the original zero result in this wrapper. */
        if (mc_lookup_allocation(pointer, 0x4b, &record) == 1) {
            result = mc_raw_compat_realloc(pointer - mc_guard_width, total);
            if (!result)
                failed = 1;
            if (!failed) {
                mc_remove_allocation(&record);
                failed = mc_add_allocation(0x4b, result, total) != 0;
                result += mc_guard_width;
            }
        }
        if (failed == 1) {
            result = 0;
            mc_raise(13);
            mc_report(mc_msg_nomemory, mc_context(), size, mc_allocation_sequence);
        }
    }
    mc_leave();
    return result;
}

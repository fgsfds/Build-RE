#include "mcalloc.h"

extern uint8 mc_suppressed;
extern uint32 mc_realloc_count;

uint32 mc_allocate(uint32);
#pragma aux mc_allocate modify exact [eax]
uint32 mc_raw_realloc(uint32, uint32);
#pragma aux mc_raw_realloc modify exact [eax ebx ecx edx]
uint32 mc_checked_realloc(uint32, uint32);
#pragma aux mc_checked_realloc modify exact [eax edx]

uint32 mc_checked_realloc(uint32 pointer, uint32 size)
{
    struct mc_allocation record;
    uint32 total, result = 0, old_suppressed;
    uint8 failed = 0;
    int kind;
    mc_enter(20);
    if (!mc_is_active())
        result = mc_raw_realloc(pointer, size);
    else {
        if (!pointer) {
            old_suppressed = mc_suppressed;
            mc_leave();
            if (old_suppressed != mc_suppressed)
                ++mc_suppressed;
            return mc_allocate(size);
        }

        ++mc_realloc_count;
        total = 2 * mc_guard_width + size;
        if (total > (uint32)-33)
            failed = 1;

        /* Foreign pointers bypass guard adjustment. */
        kind = mc_lookup_allocation(pointer, 20, &record);
        if (kind == 1) {
            result = mc_raw_realloc(pointer - mc_guard_width, total);
            if (!result)
                failed = 1;
            if (!failed) {
                mc_trace_flags |= 16;
                mc_remove_allocation(&record);
                failed = mc_add_allocation(20, result, total) != 0;
                result += mc_guard_width;
            }
        } else if (kind == 2) {
            result = mc_raw_realloc(pointer, size);
            if (!result)
                failed = 1;
        }

        if (failed) {
            result = 0;
            mc_raise(13);
            mc_report(mc_msg_nomemory, mc_context(), size, mc_realloc_count);
        }
    }
    mc_leave();
    return result;
}

/* Restored from the pinned MemCheck runtime in RDH.EXE. */
#include "mcalloc.h"

void mc_raw_fill(uint32, uint32, uint32);
#pragma aux mc_raw_fill modify exact [eax edx ebx]

uint32 mc_calloc(uint32 count, uint32 size);
#pragma aux mc_calloc modify exact [eax edx]

uint32 mc_calloc(uint32 count, uint32 size)
{
    uint8 operation, active, failed;
    uint32 total, bytes, result;
    result = 0;
    total = bytes = count * size;
    failed = 0;
    active = 0;
    operation = (mc_trace_flags & 32) ? (uint8)0x24 : (uint8)0xe;
    mc_enter(operation);
    if (mc_is_active()) {
        /* Count the request before testing the padded size for overflow. */
        ++mc_allocation_sequence;
        total = bytes + 2 * mc_guard_width;
        if (total > (uint32)-33)
            failed = 1;
        active = 1;
    }
    if (!failed) {
        result = mc_raw_allocate(total);
        if (result)
            mc_raw_fill(result, 0, total);
        else
            failed = 1;
    }
    if (active == 1) {
        if (!failed && mc_add_allocation(operation, result, total))
            failed = 1;
        if (!failed)
            result += mc_guard_width;
        else {
            mc_raise(13);
            mc_report(mc_msg_nomemory, mc_context(), bytes, mc_allocation_sequence);
            result = 0;
        }
    }
    mc_leave();
    return result;
}

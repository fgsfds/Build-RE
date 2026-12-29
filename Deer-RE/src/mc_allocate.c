/* The free path returns through the allocator's saved registers. */
#include "mcalloc.h"

extern uint32 mc_realloc_count;
uint32 mc_allocate(uint32);
#pragma aux mc_allocate modify exact [eax]
void mc_free(uint32);
#pragma aux mc_free modify exact [eax]

uint32 mc_allocate(uint32 size)
{
    /* The original overflow path reaches cleanup without assigning raw. */
    uint8 failed;
    uint32 raw, result = 0, total;
    uint8 operation;

    failed = 0;
    if (mc_trace_flags & 32)
        operation = 36;
    else
        operation = 16;
    mc_enter(operation);
    if (!mc_is_active()) {
        result = mc_raw_allocate(size);
    } else {
        ++mc_realloc_count;
        total = size + mc_guard_width * 2;
        if (total > (uint32)-33) {
            failed = 1;
        } else {
            raw = mc_raw_allocate(total);
            if (!raw || mc_add_allocation(operation, raw, total))
                failed = 1;
            else
                result = raw + mc_guard_width;
        }
        if (failed) {
            mc_raise(13);
            mc_report(mc_msg_nomemory, mc_context(), size, mc_realloc_count);
            if (raw)
                mc_raw_free(raw);
            result = 0;
        }
    }
    mc_leave();
    return result;
}

void mc_free(uint32 pointer)
{
    struct mc_allocation record;
    uint32 kind = 1;
    uint8 operation;

    if (mc_trace_flags & 64)
        operation = 28;
    else
        operation = 15;
    mc_enter(operation);
    if (mc_is_active()) {
        if (!pointer)
            kind = 0;
        else
            kind = mc_lookup_allocation(pointer, operation, &record);
        if (kind == 1) {
            mc_remove_allocation(&record);
            pointer -= mc_guard_width;
        } else if (kind == 2) {
            kind = 1;
        }
    }
    if (kind == 1)
        mc_raw_free(pointer);
    mc_leave();
}

/* Pascal entry points and their register-call wrappers have separate shared returns. */
#include "mcalloc.h"

extern uint32 mc_allocation_sequence;
#pragma aux (__cdecl) mc_report modify exact [eax ecx edx]
uint32 __pascal mc_pascal_allocate(uint32);
#pragma aux (__pascal) mc_pascal_allocate modify exact [eax ebx ecx edx]
void __pascal mc_pascal_free(uint32);
#pragma aux (__pascal) mc_pascal_free modify exact [eax ebx ecx edx]
uint32 mc_allocate_compat(uint32);
#pragma aux mc_allocate_compat modify exact [eax]
void mc_free_compat(uint32);
#pragma aux mc_free_compat modify exact [eax]

uint32 __pascal mc_pascal_allocate(uint32 size)
{
    uint32 result = 0, raw = 0, total;
    uint8 failed = 0, operation;

    if (mc_trace_flags & 32)
        operation = 36;
    else
        operation = 0x4d;
    mc_enter(operation);
    if (!mc_is_active()) {
        result = mc_raw_allocate(size);
    } else {
        ++mc_allocation_sequence;
        total = size + 2 * mc_guard_width;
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
            mc_report(mc_msg_nomemory, mc_context(), size, mc_allocation_sequence);
            if (raw)
                mc_raw_free(raw);
            result = 0;
        }
    }
    mc_leave();
    return result;
}

uint32 mc_allocate_compat(uint32 size)
{
    return mc_pascal_allocate(size);
}

void __pascal mc_pascal_free(uint32 pointer)
{
    struct mc_allocation record;
    uint32 kind = 1;
    uint8 operation;

    if (mc_trace_flags & 64)
        operation = 28;
    else
        operation = 0x4c;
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

void mc_free_compat(uint32 pointer)
{
    mc_pascal_free(pointer);
}

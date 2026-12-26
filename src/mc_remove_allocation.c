#include "mctrack.h"

extern uint32 mc_remove_count;
extern uint8 mc_flags0, mc_trace_flags, mc_fill_character;
extern char mc_s_6d34[];

void mc_far_fill(void __far *, uint32, uint32);
#pragma aux mc_far_fill parm [eax dx] [ebx] [ecx] modify exact [eax ebx ecx edx]
uint32 __pascal mc_tree_delete(uint32);
#pragma aux (__pascal) mc_tree_delete modify exact [eax edx]
uint32 __pascal mc_remove_allocation(struct mc_allocation *);
#pragma aux (__pascal) mc_remove_allocation modify exact [eax ebx ecx edx]

uint32 __pascal mc_remove_allocation(struct mc_allocation *record)
{
    uint32 status, length;

    if ((uint8)record->flags != 4 && (uint8)record->flags != 0x56) {
        mc_total_removed += record->size - mc_guard_width * 2;
        /* After realloc, the old address may no longer belong to this block. */
        if (mc_flags0 & 128) {
            int clear = !(mc_trace_flags & 16);
            if (clear) {
                length = 0x8000;
                if (length > record->size)
                    length = record->size;
                mc_far_fill(record->address, mc_fill_character, length);
            }
        }
        mc_trace_flags &= ~16;
    }

    status = mc_tree_delete((uint32)record->address);
    if (status) {
        mc_raise(9);
        mc_report(mc_msg_tree, mc_context(), mc_s_6d34, status);
    } else {
        ++mc_remove_count;
        if (mc_allocation_callback) {
            ++mc_callback_depth;
            mc_adjust_allocation(record);
            mc_allocation_callback(2, record);
            mc_unadjust_allocation(record);
            --mc_callback_depth;
        }
    }
    return status;
}

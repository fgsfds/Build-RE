#include "mctrack.h"
#include "MCTEXT.H"

extern uint32 mc_add_count, mc_total_added, mc_live_bytes, mc_peak_bytes;

void __pascal mc_initialize_allocation(struct mc_allocation *, uint8, uint32, uint32);
#pragma aux (__pascal) mc_initialize_allocation modify exact [eax ebx ecx edx]
uint32 __pascal mc_tree_insert(uint32, struct mc_allocation *);
#pragma aux (__pascal) mc_tree_insert modify exact [eax ebx ecx edx]
void __pascal mc_write_guard(uint32);
#pragma aux (__pascal) mc_write_guard modify exact [eax ebx ecx edx]
void __pascal mc_write_end_guard(uint32, uint32);
#pragma aux (__pascal) mc_write_end_guard modify exact [eax ebx ecx edx]
uint32 __pascal mc_add_allocation(uint8, uint32, uint32);
#pragma aux (__pascal) mc_add_allocation modify exact [eax ebx ecx edx]

uint32 __pascal mc_add_allocation(uint8 operation, uint32 pointer, uint32 size)
{
    struct mc_allocation record;
    struct mc_allocation *item = &record;
    uint32 status, bytes;

    mc_initialize_allocation(item, operation, pointer, size);
    status = mc_tree_insert((uint32)item->address, item);
    if (status) {
        if (status != 3) {
            mc_raise(9);
            mc_report(mc_msg_tree, mc_context(), mc_text_insert_error, status);
        }
    } else {
        ++mc_add_count;
        if (!(item->flags & 0x400)) {
            mc_write_guard(pointer);
            mc_write_end_guard(pointer, size);
            bytes = size - mc_guard_width * 2;
            mc_total_added += bytes;
            mc_live_bytes = mc_total_added - mc_total_removed;
            if (mc_live_bytes > mc_peak_bytes)
                mc_peak_bytes = mc_live_bytes;
        }
        if (mc_allocation_callback) {
            ++mc_callback_depth;
            mc_adjust_allocation(item);
            mc_allocation_callback(1, item);
            mc_unadjust_allocation(item);
            --mc_callback_depth;
        }
    }
    return status;
}

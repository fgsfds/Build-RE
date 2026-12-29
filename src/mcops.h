/* Operation nesting and the heap monitor share a single callback slot.
 * The monitor may call MemCheck again while the busy word is set. */
#ifndef MC_OPS_H
#define MC_OPS_H

#include "MCRUN.H"

struct mc_heap_request {
    uint32 enable;
    uint32 *busy;
    uint32 reserved;
};
typedef void __cdecl mc_heap_callback(struct mc_heap_request *);

extern mc_heap_callback *mc_heap_pending;
extern uint32 mc_heap_busy;
extern runtime_callback *mc_begin_callback, *mc_end_callback;
extern uint32 mc_operation_count;
extern uint8 mc_operation;
extern char *mc_msg_pointer, *mc_destination_role, *mc_source_role;

void __pascal mc_set_heap_handler(mc_heap_callback *);
void __pascal mc_set_heap_mode(uint32);
#pragma aux (__pascal) mc_set_heap_mode modify exact [eax ebx ecx edx]
uint32 mc_heap_trace(void);
#pragma aux mc_heap_trace modify exact [eax ebx ecx edx]
void mc_stack_trace(void);
#pragma aux mc_stack_trace modify exact [eax ebx ecx edx]
void mc_begin_operation(void);
#pragma aux mc_begin_operation modify exact [eax ebx ecx edx]
void mc_end_operation(void);
#pragma aux mc_end_operation modify exact [eax ebx ecx edx]

uint32 __pascal mc_check_small_pointer(uint32, const char *, uint32);
#pragma aux (__pascal) mc_check_small_pointer modify exact [eax ebx ecx edx]
uint32 __pascal mc_check_buffers(uint32, uint32, uint32, uint32, uint32, struct mc_allocation *);
#pragma aux (__pascal) mc_check_buffers modify exact [eax ebx ecx edx]
uint8 mc_slow_active(void);
#pragma aux mc_slow_active value [al] modify exact [eax]
uint32 mc_allocation_size(uint32);
#pragma aux mc_allocation_size modify exact [eax]
uint32 mc_checked_size(uint32);
#pragma aux mc_checked_size modify exact [eax]

#endif

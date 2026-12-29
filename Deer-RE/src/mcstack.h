/* Stack sampling and overflow reporting share one state byte. */
#ifndef MC_STACK_H
#define MC_STACK_H

#include "MCRUN.H"

struct stack_snapshot {
    uint32 top, bottom, danger, minimum, danger_bytes;
};

typedef char stack_snapshot_size_check[sizeof(struct stack_snapshot) == 20 ? 1 : -1];
extern struct stack_snapshot mc_saved_stack;
extern uint8 mc_scan_tick;
extern uint32 mc_stack_top, mc_stack_minimum, mc_stack_flags;
extern uint32 _STACKLOW, _STACKTOP;
extern runtime_callback *mc_stack_callback;

uint8 mc_in_stack(uint32);
#pragma aux mc_in_stack value [al] modify exact [eax]
uint32 mc_scan_stack(void);
#pragma aux mc_scan_stack modify exact [eax]
uint32 mc_current_stack(void);
#pragma aux mc_current_stack modify exact [eax]
uint32 mc_mark_stack_failure(void);
#pragma aux mc_mark_stack_failure modify exact [eax ebx ecx edx]
void mc_dispatch_stack_failure(void);
#pragma aux mc_dispatch_stack_failure modify exact [eax ecx edx]
void mc_stack_trace(void);
#pragma aux mc_stack_trace modify exact [eax ebx ecx edx]
uint32 mc_stack_failed(void);
#pragma aux mc_stack_failed modify exact [eax]

void mc_signal_stack_failure(void);
#pragma aux mc_signal_stack_failure modify exact [eax ecx edx]
void mc_clear_stack_failure(void);
#pragma aux mc_clear_stack_failure modify exact []
runtime_callback *__pascal mc_set_stack_callback(runtime_callback *);
#pragma aux (__pascal) mc_set_stack_callback modify exact [eax edx]
runtime_callback *mc_get_stack_callback(void);
#pragma aux mc_get_stack_callback modify exact [eax]

#endif

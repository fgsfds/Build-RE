/* Stack sampling and overflow reporting share one state byte. */
#ifndef MC_STACK_H
#define MC_STACK_H

#include "MCRUN.H"

extern uint8 mc_scan_tick;
extern uint32 mc_stack_minimum;
extern runtime_callback *mc_stack_callback;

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

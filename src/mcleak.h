#ifndef MC_LEAK_H
#define MC_LEAK_H

#include "mcblock.h"

/* The tree iterator fills this record before calling the report routine. */
extern struct mc_allocation mc_report_record;
extern struct mc_allocation *mc_active_record;
extern uint8 mc_report_phase;
extern uint32 mc_leak_count;

uint32 mc_report_one_allocation(void);
#pragma aux mc_report_one_allocation modify exact [eax ebx ecx edx]
uint32 __pascal mc_report_allocations(uint8);
#pragma aux (__pascal) mc_report_allocations modify exact [eax ebx ecx edx]

#endif

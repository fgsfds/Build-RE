#ifndef MC_TRACK_H
#define MC_TRACK_H

#include "mcblock.h"

typedef void __cdecl mc_record_callback(uint32, struct mc_allocation *);
typedef uint32 __cdecl mc_bad_free_callback(uint32);
extern mc_record_callback *mc_allocation_callback;
extern mc_bad_free_callback *mc_bad_free_handler;
extern uint8 mc_callback_depth;
extern uint32 mc_total_removed;
extern char *mc_msg_tree;

void __pascal mc_adjust_allocation(struct mc_allocation *);
#pragma aux (__pascal) mc_adjust_allocation modify exact [eax edx ebx]
void __pascal mc_unadjust_allocation(struct mc_allocation *);
#pragma aux (__pascal) mc_unadjust_allocation modify exact [eax edx ebx]
void __pascal mc_raise(uint32);
void __cdecl mc_report(const char *, ...);
char *mc_context(void);
#pragma aux mc_context modify exact [eax ebx ecx edx]

#endif

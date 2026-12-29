/* Near and far pointers have independent null checks and trace bits. */
#ifndef MC_NULL_H
#define MC_NULL_H

#include "MCRUN.H"

extern uint16 mc_near_null_word, mc_far_null_word;
extern uint16 mc_near_extent, mc_far_extent;

uint8 __pascal mc_near_pointer_small(uint32);
#pragma aux (__pascal) mc_near_pointer_small value [al] modify exact [eax]
uint8 __pascal mc_far_pointer_small(uint32);
#pragma aux (__pascal) mc_far_pointer_small value [al] modify exact [eax]
void mc_reset_nulls(void);
#pragma aux mc_reset_nulls modify exact []
uint32 mc_check_nulls(void);
#pragma aux mc_check_nulls modify exact [eax ebx ecx edx]

#endif

/* MemCheck diagnostic and allocation state shared with the runtime. */
#ifndef MC_STATE_H
#define MC_STATE_H

#include "MCRUN.H"

extern uint32 mc_checking;
extern uint16 mc_near_extent, mc_far_extent;
extern uint8 mc_guard_width;
extern uint32 mc_total_added, mc_total_removed, mc_live_bytes, mc_peak_bytes;
extern uint32 mc_operation_count, mc_allocation_sequence, mc_add_count, mc_remove_count;
extern uint32 mc_leaked_bytes, mc_status, mc_limit, mc_last_source;
extern struct mc_allocation *mc_active_record;
extern uint8 mc_fill_character, mc_operation, mc_severity;
extern volatile uint8 mc_message_busy, mc_log_busy;

#endif

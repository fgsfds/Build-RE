#include "MCRUN.H"

/* The counters and options are consecutive byte ranges. The stack
 * snapshot ends just before the four bytes cleared on their own. */
struct stack_snapshot {
    uint32 top, bottom, danger, minimum, danger_bytes;
};

extern uint8 mc_counters[84], mc_options[52];
extern const uint8 mc_default_options[52];
extern struct stack_snapshot mc_saved_stack;
extern uint32 mc_stack_flags, mc_stack_low, mc_stack_high, mc_initial_sp;
extern uint8 mc_align_frames;
extern uint16 mc_frame_segment;
void *mc_raw_fill(void *, int, uint32);
#pragma aux mc_raw_fill modify exact [eax edx]
void *mc_write_bytes(void *, const void *, uint32);
#pragma aux mc_write_bytes modify exact [eax]
void mc_save_segments(void);
#pragma aux mc_save_segments modify exact []

void mc_bootstrap_reset(void)
{
    mc_raw_fill(mc_counters, 0, sizeof(mc_counters));
    mc_raw_fill(&mc_saved_stack, 0, sizeof(mc_saved_stack));
    mc_enabled = 0;
    mc_write_bytes(mc_options, mc_default_options, sizeof(mc_options));
    mc_align_frames = 0xff;
    mc_save_segments();
    mc_initial_sp = mc_stack_high - 24;
    mc_saved_stack.top = mc_stack_high;
    mc_saved_stack.bottom = mc_stack_low;
    mc_saved_stack.minimum = mc_saved_stack.top;
    mc_stack_flags = 0;
    mc_frame_segment = 0;
}

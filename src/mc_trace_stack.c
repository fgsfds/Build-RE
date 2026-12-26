#include "MCRUN.H"

extern uint8 mc_trace_active, mc_trace_count;
extern const char *mc_trace_title;
extern const char mc_map_command[], mc_map_required[];

int __cdecl mc_log_printf(const char *, ...);
void mc_log_stack_base(void);
#pragma aux mc_log_stack_base modify exact [eax ecx edx]
/* The stack walker in library_shutdown.asm returns the frame count in AX. */
short mc_walk_frames(void);
#pragma aux mc_walk_frames value [ax] modify exact [eax ebx]

int __pascal mc_trace_stack(const char *title)
{
    int result = 0;

    mc_enter(12);
    if ((mc_enabled && !mc_trace_active) || mc_callback_depth) {
        mc_trace_active = 1;
        mc_trace_title = title;
        ++mc_trace_count;
        if (mc_trace_count == 1) {
            mc_log_printf(mc_map_command);
            mc_log_printf(mc_map_required);
            mc_log_stack_base();
        }
        result = mc_walk_frames();
        mc_trace_active = 0;
    }
    mc_leave();
    return result;
}

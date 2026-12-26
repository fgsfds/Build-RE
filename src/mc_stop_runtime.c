/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCRUN.H"

uint32 mc_stop_runtime(void)
{
    int allowed, manual;
    if (mc_trace_flags & 128)
        mc_flags0 &= ~8;
    mc_enter(1);
    if (mc_enabled && !mc_stop_busy && (allowed = !(mc_extra_flags & 1)) &&
        ((manual = !(mc_flags0 & 64)) || (mc_trace_flags & 128))) {
        mc_stop_busy = 1;
        mc_report_allocations(1);
        mc_tree_close();
        mc_log_summary();
        ++mc_callback_depth;
        mc_final_callback();
        --mc_callback_depth;
        mc_log_close();
        if (mc_extra_flags & 4) {
            mc_restore_vectors();
            mc_extra_flags &= ~4;
        }
        mc_enabled = 0;
        mc_trace_flags &= ~4;
        mc_reference_count = 0;
        mc_stop_busy = 0;
    }
    mc_leave();
    return mc_error_bits_value;
}

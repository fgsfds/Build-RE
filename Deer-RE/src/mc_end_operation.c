#include "MCOPS.H"

void mc_end_operation(void)
{
    if (mc_end_callback) {
        ++mc_callback_depth;
        mc_end_callback();
        --mc_callback_depth;
    }
    mc_trace_flags &= 0x9f;
}

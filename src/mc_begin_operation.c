#include "MCOPS.H"

void mc_begin_operation(void)
{
    if (mc_last_operation != 8)
        mc_heap_trace();
    if (mc_stack_state & 1)
        mc_stack_trace();
    if (mc_begin_callback) {
        ++mc_callback_depth;
        mc_begin_callback();
        --mc_callback_depth;
    }
    ++mc_operation_count;
}

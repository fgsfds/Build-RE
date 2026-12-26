/* Restored from the pinned MemCheck runtime in RDH.EXE. */
#include "mcrun.h"

extern uint16 mc_near_null_word, mc_far_null_word;
extern char *mc_near_name, *mc_far_name, *mc_msg_null;

uint32 mc_heap_trace(void)
{
    uint32 result = 0;
    int first_report;
    if (mc_enabled) {
        if (mc_flags0 & 16) {
            first_report = !(mc_trace_flags & 1);
            if (first_report && mc_near_null_word) {
                mc_trace_flags |= 1;
                result = 1;
            }
        }
        if ((mc_flags0 & 8) && !result) {
            first_report = !(mc_trace_flags & 2);
            if (first_report && mc_far_null_word) {
                mc_trace_flags |= 2;
                result = 2;
            }
        }
        if (result) {
            mc_raise(6);
            mc_report(mc_msg_null, mc_context(), result == 1 ? mc_near_name : mc_far_name);
        }
    }
    return result;
}

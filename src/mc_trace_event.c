/* Restored from the pinned MemCheck runtime in RDH.EXE. */
#include "mcrun.h"

extern char mc_s_9014[], mc_s_9017[], mc_s_9026[], mc_s_9034[], mc_s_9045[];
extern char mc_trace_begin_text[], mc_trace_end_text[];
extern char mc_trace_frame_text[], mc_trace_repeat_text[];
extern char mc_trace_limit_text[], mc_trace_invalid_text[];
extern uint32 mc_trace_last_offset;
extern uint16 mc_trace_last_selector;
extern short mc_trace_repeat_count, mc_trace_depth;
extern int mc_trace_limit;
extern char *mc_trace_comment;
int __cdecl mc_log_printf(const char *, ...);
int mc_log_flush(void);
#pragma aux mc_log_flush modify exact [eax edx]
uint32 mc_logging_enabled(void);
#pragma aux mc_logging_enabled modify exact [eax]
void __cdecl mc_trace_event(uint32 event, uint32 selector, uint32 far_selector, uint32 offset);
#pragma aux (__cdecl) mc_trace_event modify exact [eax ecx edx]

void __cdecl mc_trace_event(uint32 event, uint32 selector, uint32 far_selector, uint32 offset)
{
    uint32 frame_selector = selector;
    switch ((uint16)event) {
        case 0x80: {
            mc_log_printf(mc_s_9014, mc_trace_begin_text);
            if (mc_logging_enabled())
                mc_log_printf(mc_s_9017, mc_context());
            mc_log_printf(mc_s_9026, mc_trace_comment);
            mc_trace_depth = 0;
            mc_trace_repeat_count = 0;
            mc_trace_last_selector = 0;
            mc_trace_last_offset = 0;
            return;
        }
        case 0x81: {
            mc_log_printf(mc_s_9014, mc_trace_end_text);
            mc_log_flush();
            return;
        }
        case 1:
            frame_selector = far_selector;
            /* A far call supplies a different selector. Fall through. */
        case 2: {
            ++mc_trace_depth;
            if ((int)mc_trace_depth < mc_trace_limit) {
                if ((uint16)frame_selector == mc_trace_last_selector &&
                    offset == mc_trace_last_offset)
                    ++mc_trace_repeat_count;
                else {
                    if (mc_trace_repeat_count > 2)
                        mc_log_printf(mc_s_9034, mc_trace_repeat_text, (int)mc_trace_repeat_count - 2);
                    mc_trace_repeat_count = 0;
                }
                if (mc_trace_repeat_count <= 2)
                    mc_log_printf(mc_s_9045, mc_trace_frame_text, (uint32)(uint16)frame_selector, offset,
                                  (uint16)event == 1 ? 0x46 : 0x4e);
                else
                    --mc_trace_depth;
                mc_trace_last_selector = (uint16)frame_selector;
                mc_trace_last_offset = offset;
            } else if ((int)mc_trace_depth == mc_trace_limit)
                mc_log_printf(mc_trace_limit_text, (int)mc_trace_depth);
            return;
        }
        /* Event zero follows the same diagnostic path as unknown events. */
        case 0:
        default:
            mc_log_printf(mc_trace_invalid_text);
    }
}

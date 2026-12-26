/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
typedef unsigned char uint8;
typedef unsigned short uint16;
typedef unsigned uint32;
typedef void runtime_callback(void);
#pragma aux runtime_callback modify exact [eax ebx ecx edx]
extern uint8 mc_scan_tick,mc_stack_state,mc_callback_depth;
extern uint16 mc_scan_frequency;
extern uint32 mc_stack_minimum,mc_stack_danger;
extern runtime_callback *mc_stack_callback;
uint32 mc_scan_stack(void);
#pragma aux mc_scan_stack modify exact [eax]
uint32 mc_current_stack(void);
#pragma aux mc_current_stack modify exact [eax]
uint32 mc_mark_stack_failure(void);
#pragma aux mc_mark_stack_failure modify exact [eax ebx ecx edx]
void mc_dispatch_stack_failure(void);
#pragma aux mc_dispatch_stack_failure modify exact [eax ecx edx]
void mc_stack_trace(void);
#pragma aux mc_stack_trace modify exact [eax ebx ecx edx]
uint32 mc_stack_failed(void);
#pragma aux mc_stack_failed modify exact [eax]

uint32 mc_stack_failed(void)
{
    return (mc_stack_state & 2) != 0;
}

void mc_stack_trace(void)
{
    uint32 sample;
    if (!(mc_stack_state & 1))
        return;
    if (mc_stack_state & 8) {
        int frequency = mc_scan_frequency;
        uint8 tick = mc_scan_tick;
        int remainder = (int)tick % frequency;
        mc_scan_tick = tick + 1;
        if (!remainder) {
            sample = mc_scan_stack();
            if (sample >= mc_stack_minimum)
                sample = mc_stack_minimum;
            mc_stack_minimum = sample;
        }
    } else {
        sample = mc_current_stack();
        if (sample >= mc_stack_minimum)
            sample = mc_stack_minimum;
        mc_stack_minimum = sample;
    }
    if (mc_stack_minimum <= mc_stack_danger)
        mc_dispatch_stack_failure();
}

/* Also reached directly from mc_signal_stack_failure at 0x73795. */
void mc_dispatch_stack_failure(void)
{
    if (!mc_mark_stack_failure()) {
        ++mc_callback_depth;
        if (mc_stack_callback)
            mc_stack_callback();
        --mc_callback_depth;
    }
}

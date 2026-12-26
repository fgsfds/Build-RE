#include "MCRUN.H"

extern uint32 mc_heap_pending, mc_heap_busy;
void __pascal mc_set_heap_mode(uint32);
#pragma aux (__pascal) mc_set_heap_mode modify exact [eax ebx ecx edx]

void __pascal mc_set_source(const char *file, uint32 line)
{
    if (mc_heap_pending) {
        int idle = mc_heap_busy == 0;
        if (idle)
            mc_set_heap_mode(0);
    }
    mc_initial_file = file;
    mc_initial_line = line;
    if (mc_enabled && !mc_depth) {
        mc_file = file;
        mc_line = line;
        mc_suppressed++;
    }
}

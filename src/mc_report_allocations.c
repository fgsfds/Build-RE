#include "MCLEAK.H"

uint32 mc_tree_first(void);
#pragma aux mc_tree_first modify exact [eax edx]
uint32 __pascal mc_tree_step(struct mc_allocation *);
#pragma aux (__pascal) mc_tree_step modify exact [eax edx]
void mc_finish_tree_iteration(void);
#pragma aux mc_finish_tree_iteration modify exact []

uint32 __pascal mc_report_allocations(uint8 phase)
{
    uint32 result = 0;

    mc_report_phase = phase;
    mc_active_record = &mc_report_record;
    if (!mc_tree_first()) {
        while (!mc_tree_step(&mc_report_record))
            result |= mc_report_one_allocation();
        mc_finish_tree_iteration();
    }
    return result;
}

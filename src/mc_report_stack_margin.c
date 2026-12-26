#include "MCRUN.H"

extern const char mc_stack_margin_format[];
int mc_log_flush(void);
#pragma aux mc_log_flush modify exact [eax edx]
uint32 __pascal mc_stack_metric(uint32);
#pragma aux (__pascal) mc_stack_metric modify exact [eax edx]

void mc_report_stack_margin(void);
#pragma aux mc_report_stack_margin modify exact [eax ecx edx]

void mc_report_stack_margin(void)
{
    mc_log_flush();
    mc_report(mc_stack_margin_format, mc_context(), mc_stack_metric(5));
    mc_log_flush();
}

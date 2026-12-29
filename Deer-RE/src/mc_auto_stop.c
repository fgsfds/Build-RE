/* Auto-initialized MemCheck sessions are closed by this exit callback. */
#include "MCRUN.H"

void mc_auto_stop(void);
#pragma aux mc_auto_stop modify exact [eax]

void mc_auto_stop(void)
{
    mc_trace_flags |= 0x80;
    if (mc_enabled != 0 && (mc_flags0 & 0x40) != 0)
        mc_stop_runtime();
}

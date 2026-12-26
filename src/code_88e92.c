/* Auto-initialized MemCheck sessions are closed by this exit callback. */
#include "MCRUN.H"

void code_88e92(void);
#pragma aux code_88e92 modify [eax]

void code_88e92(void)
{
    mc_trace_flags |= 0x80;
    if (mc_enabled != 0 && (mc_flags0 & 0x40) != 0)
        mc_stop_runtime();
}

const uint8 code_88e92_tail = 0xc3;

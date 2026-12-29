/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
#include "MCTEXT.H"

int __cdecl mc_log_printf(const char *, ...);
#pragma aux (__cdecl) mc_log_printf modify exact [eax ecx edx]
void mc_banner(void);
#pragma aux mc_banner modify exact [eax]

void mc_banner(void)
{
    mc_log_printf(mc_text_banner, mc_text_build_date);
}

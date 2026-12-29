/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
extern unsigned char mc_extra_flags;
void mc_stack_trace(void);
#pragma aux mc_stack_trace modify exact [eax ebx ecx edx]
void mc_refresh_stack_metric(void);
#pragma aux mc_refresh_stack_metric modify exact [eax]

void mc_refresh_stack_metric(void)
{
    if (!(mc_extra_flags & 1))
        mc_stack_trace();
}

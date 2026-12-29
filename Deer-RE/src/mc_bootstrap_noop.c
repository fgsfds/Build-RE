/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
void mc_bootstrap_noop(void);
#pragma aux mc_bootstrap_noop modify exact []

void mc_bootstrap_noop(void)
{
}

/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
void mc_exception_noop(void);
#pragma aux mc_exception_noop modify exact []

void mc_exception_noop(void)
{
}

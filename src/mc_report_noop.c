/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
void mc_report_noop(void);
#pragma aux mc_report_noop modify exact []

void mc_report_noop(void)
{
}

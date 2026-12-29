/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
#include "MCRUN.H"

unsigned long time(unsigned long *);
#pragma aux time modify exact [eax]
void mc_wait_tick(void);
#pragma aux mc_wait_tick modify exact [eax]

void mc_wait_tick(void)
{
    unsigned long start = time(0);

    while (start == time(0)) {
    }
}

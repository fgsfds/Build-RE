#include "MCRUN.H"

uint8 mc_is_checking(void);
#pragma aux mc_is_checking value [al] modify exact [eax]

uint8 mc_is_checking(void)
{
    int allowed;

    if (!mc_enabled || mc_depth != 1)
        goto fail;
    /* The slow entry joins this test after its own flag check. */
    if ((mc_flags1 & 4) && !mc_suppressed)
        goto inactive;
    allowed = 1;
test:
    if (allowed)
        return 1;
    goto fail;
inactive:
    allowed = 0;
    goto test;
fail:
    return 0;
}

#include "MCRUN.H"

/* Watcom folds these tail calls into jumps. Both public entries use the
 * same suppression test and the same zero return. */
static uint8 checking_allowed(void);
#pragma aux checking_allowed value [al] modify exact [eax]
static uint8 checking_disabled(void);
#pragma aux checking_disabled value [al] modify exact [eax]
uint8 mc_is_checking(void);
#pragma aux mc_is_checking value [al] modify exact [eax]
uint8 mc_slow_active(void);
#pragma aux mc_slow_active value [al] modify exact [eax]

uint8 mc_is_checking(void)
{
    if (!mc_enabled || mc_depth != 1)
        return checking_disabled();
    return checking_allowed();
}

static uint8 checking_allowed(void)
{
    int allowed;

    if ((mc_flags1 & 4) && !mc_suppressed)
        goto inactive;
    allowed = 1;
test:
    if (allowed)
        return 1;
    return checking_disabled();
inactive:
    allowed = 0;
    goto test;
}

static uint8 checking_disabled(void)
{
    return 0;
}

uint8 mc_slow_active(void)
{
    int active;

    if (mc_enabled && mc_depth == 1) {
        active = !(mc_flags0 & 2);
        if (active)
            goto enabled;
    }
    return checking_disabled();
enabled:
    return checking_allowed();
}

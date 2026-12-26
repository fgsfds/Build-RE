/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCRUN.H"

/* Early returns from initialization share the return at the end of this test. */
uint32 mc_has_environment(void)
{
    uint32 found;
    if (mc_get_environment(mc_environment) || mc_get_environment(mc_s_811c))
        found = 1;
    else
        found = 0;
    if (!found) {
        if (++mc_environment_tries == 20)
            mc_trace_flags |= 4;
    }
    return found;
}

void mc_initialize_runtime(void)
{
    if (mc_trace_flags & 4)
        return;
    if (!mc_has_environment())
        return;
    mc_bootstrap_reset();
    mc_trace_flags |= 4;
    mc_parse_options(&mc_flags0);
    /* Zero clears a setting. The sentinel keeps the value parsed from the environment. */
    switch (mc_override_autoinit) {
        case 0:
            mc_flags0 &= ~64;
            break;
        case 26:
            break;
        default:
            mc_flags0 |= 64;
            break;
    }
    switch (mc_override_profile) {
        case 0:
            mc_flags1 &= ~8;
            break;
        case 26:
            break;
        default:
            mc_flags1 |= 8;
            break;
    }
    switch (mc_override_validation) {
        case 0:
            mc_flags1 &= ~128;
            break;
        case 26:
            break;
        default:
            mc_flags1 |= 128;
            break;
    }
    if (!(mc_flags1 & 128)) {
        mc_search_heap = 0;
        mc_code_writes = 1;
    }
    switch (mc_override_frequency) {
        case 0:
            mc_stack_state &= ~8;
            break;
        case 26:
            break;
        default:
            mc_scan_frequency = mc_override_frequency;
            mc_stack_state |= 8;
            break;
    }
    {
        uint16 zone = mc_override_danger;
        if (zone != 0xff1a)
            mc_danger_zone = zone;
    }
    switch (mc_override_logging) {
        case 0:
            mc_flags1 &= ~16;
            break;
        case 26:
            break;
        default:
            mc_flags1 |= 16;
            break;
    }
    /* The trace override alone uses 27. */
    switch (mc_override_trace) {
        case 0:
            mc_flags1 &= ~64;
            break;
        case 27:
            break;
        default:
            mc_flags1 |= 64;
            break;
    }
    switch (mc_override_flush) {
        case 0:
            mc_flags1 &= ~32;
            break;
        case 26:
            break;
        default:
            mc_flags1 |= 32;
            break;
    }
    if (mc_danger_zone < 80)
        mc_danger_zone = 80;
    {
        uint32 danger = mc_danger_bytes = mc_danger_zone;
        mc_stack_danger = mc_stack_bottom + danger;
    }
    if (!(mc_flags0 & 32)) {
        mc_flags1 &= ~8;
        mc_danger_zone = 0;
        mc_scan_frequency = 0;
    }
    mc_flags1 |= 2;
    if (mc_flags0 & 64) {
        mc_start_runtime(mc_s_8121, 0, mc_initial_configuration);
        mc_post_start();
        mc_bootstrap_noop();
    }
}

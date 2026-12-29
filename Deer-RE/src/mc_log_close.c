/* Restored from the pinned MemCheck settings/logging instructions; see docs/RDH.md. */
#include "MCLOGIO.H"

int mc_log_close(void)
{
    int enabled = (mc_flags1 & 16) != 0;
    int result;
    if (!enabled)
        return enabled;
    result = mc_close_stream(mc_log_stream);
    mc_log_stream = 0;
    return result;
}

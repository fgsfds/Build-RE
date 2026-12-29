/* Restored from the pinned MemCheck settings/logging instructions; see docs/RDH.md. */
#include "MCLOGIO.H"

extern char *log_name(char *);
#pragma aux log_name = parm [eax] value [eax] modify exact [];

void *__pascal mc_log_open(const char *mode)
{
    int enabled = (mc_flags1 & 16) != 0;
    void *result;
    if (!enabled)
        return 0;
    result = mc_open_stream(log_name(mc_log_filename), mode);
    mc_log_stream = result;
    return result;
}

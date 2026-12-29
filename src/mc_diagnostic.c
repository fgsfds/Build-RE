#include "MCRUN.H"

void __pascal mc_diagnostic(const char *message)
{
    mc_enter(10);
    if (mc_enabled || mc_callback_depth)
        mc_report(message);
    mc_leave();
}

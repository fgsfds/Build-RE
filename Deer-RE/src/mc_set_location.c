#include "MCRUN.H"

extern uint32 mc_limit;

void __pascal mc_set_location(const char *file, uint32 line, uint32 limit)
{
    mc_set_source(file, line);
    if (mc_suppressed == 1)
        mc_limit = limit;
}

#include "MCSTATE.H"

struct mc_allocation *mc_get_active_record(void)
{
    return mc_active_record;
}

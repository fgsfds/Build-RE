#include "MCSTATE.H"

uint32 mc_message_active(void)
{
    return mc_message_busy != 0;
}

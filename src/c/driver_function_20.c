#include "spacewar.h"

void lot7p_start_input(void)
{
    /* The engine ignores the status left in EAX. */
    lot7p_call_real_mode_driver(0x20, 0);
}

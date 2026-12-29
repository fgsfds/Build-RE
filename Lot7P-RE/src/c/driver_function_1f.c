#include "spacewar.h"

void lot7p_shutdown_input(void)
{
    /* The engine ignores the status left in EAX. */
    lot7p_call_real_mode_driver(0x1f, 0);
}

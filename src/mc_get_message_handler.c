/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
#include "MCRUN.H"

mc_message_callback *mc_get_message_handler(void)
{
    return mc_message_handler;
}

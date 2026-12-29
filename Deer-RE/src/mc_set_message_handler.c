/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
#include "MCRUN.H"

/* A null argument queries the current handler without replacing it. */
mc_message_callback *__pascal mc_set_message_handler(mc_message_callback *handler)
{
    mc_message_callback *previous = mc_message_handler;

    if (handler)
        mc_message_handler = handler;
    return previous;
}

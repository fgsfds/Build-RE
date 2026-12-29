#include "MCOPS.H"

void __pascal mc_set_heap_handler(mc_heap_callback *handler)
{
    mc_heap_pending = handler;
}

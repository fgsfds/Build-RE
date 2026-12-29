#include "MCOPS.H"

extern char mc_s_6ce8[];

void __pascal mc_set_heap_mode(uint32 enable)
{
    struct mc_heap_request request;

    if (mc_heap_pending) {
        request.enable = enable;
        request.busy = &mc_heap_busy;
        request.reserved = 0;
        if (!enable && mc_heap_busy) {
            mc_message(mc_s_6ce8);
            mc_heap_pending = 0;
        } else {
            mc_heap_pending(&request);
        }
    }
}

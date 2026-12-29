#include "MCOPS.H"
#include "MCTEXT.H"


void __pascal mc_set_heap_mode(uint32 enable)
{
    struct mc_heap_request request;

    if (mc_heap_pending) {
        request.enable = enable;
        request.busy = &mc_heap_busy;
        request.reserved = 0;
        if (!enable && mc_heap_busy) {
            mc_message(mc_text_hook_reentry);
            mc_heap_pending = 0;
        } else {
            mc_heap_pending(&request);
        }
    }
}

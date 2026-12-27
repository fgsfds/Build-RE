#include "mouse.h"

void lot7p_shutdown_mouse_extension(void)
{
    if (lot7p_mouse_ready) {
        lot7p_set_mouse_callback(0, 0);
        if (PACKET) {
            lot7p_free_mouse_packet(RELEASE_SELECTOR);
            PACKET = 0;
        }
        lot7p_mouse_ready = 0;
    }
}

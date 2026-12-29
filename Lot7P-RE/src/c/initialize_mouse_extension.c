#include "mouse.h"

int lot7p_initialize_mouse_extension(void)
{
    struct extension_info info;
    int found = 0;

    if (lot7p_mouse_ready)
        return 1;
    lot7p_mouse_extension_byte = 0;
    if (!lot7p_get_interrupt_vector(0x33))
        return 0;
    REGS.x.eax = 0;
    lot7p_dos_interrupt(0x33, &REGS, &REGS);
    if (!REGS.x.eax)
        return 0;

    PACKET = lot7p_allocate_mouse_packet(64, &ALLOCATION_SEGMENT, &ALLOCATION_SELECTOR);
    if (!PACKET)
        return 0;
    if (lot7p_query_mouse_extension(&info))
        found = 1;
    if (found) {
        if (info.type) {
            lot7p_mouse_extension_byte = info.type;
            lot7p_mouse_ready = 1;
        }
    }
    if (!lot7p_mouse_ready) {
        if (PACKET) {
            lot7p_free_mouse_packet(RELEASE_SELECTOR);
            PACKET = 0;
        }
    }
    return lot7p_mouse_ready;
}

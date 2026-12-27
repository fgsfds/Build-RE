/* Adapted from Deer-RE GF1DMA. See LICENSES/README.md. */
#include "voiceio.h"
#include "gf1xfer.h"

extern unsigned long lot7p_voice_support_35a80(unsigned long);

void lot7p_start_dram_transfer(unsigned physical, unsigned length, unsigned address,
                               unsigned char control, unsigned short direction)
{
    lot7p_voice_transfer.page = (physical & 0xffff0000UL) >> 16;
    lot7p_voice_transfer.offset = physical;
    lot7p_voice_transfer.left = length;
    lot7p_voice_dma_state.flags = direction;
    lot7p_voice_transfer.block = 0;
    lot7p_voice_transfer.done = 0;
    /* Register 42h uses 16-byte units. Word DMA halves the low
       18 bits first, retaining the upper bank selector. */
    if (direction & 1) {
        if (!(control & 4) && lot7p_voice_selector_first >= 4) {
            address = lot7p_voice_support_35a80(address);
            control |= 4;
        }
        lot7p_write_port_byte(lot7p_voice_select_port, 0x42);
        lot7p_write_port_word(lot7p_voice_address_port, (unsigned short)(address >> 4));
    } else if (lot7p_voice_selector_second >= 4) {
        address = lot7p_voice_support_35a80(address);
        control |= 4;
    }
    lot7p_voice_dma_state.control = control | 0x21;
    lot7p_voice_startup_callback(direction);
}

/* The following public induces the final one-byte alignment. */
void lot7p_start_dram_transfer_end(void) {}

/* Adapted from Deer-RE GF1DMA. See LICENSES/README.md. */
#include "voiceio.h"
#include "gf1irq.h"
#include "gf1xfer.h"

extern void lot7p_program_voice_dma(unsigned, unsigned, unsigned short, unsigned short, unsigned short);
extern void lot7p_voice_io_delay(void);

/* Hold the page capacity in ESI across programming. Watcom may reuse
   EAX after the subtraction. The constraint emits no instructions. */
extern unsigned dma_count(unsigned);
#pragma aux dma_count = parm [esi] value [esi] modify [eax]

int lot7p_voice_startup_callback(unsigned direction)
{
    unsigned count;

    if (!lot7p_voice_busy)
        return 0;
    lot7p_voice_transfer.done += lot7p_voice_transfer.block;
    if (!lot7p_voice_transfer.left) {
        lot7p_voice_busy = 0;
        return 0;
    }
    /* The controller wraps at the end of the current page. */
    count = dma_count(0x10000UL - lot7p_voice_transfer.offset);
    if (count > lot7p_voice_transfer.left)
        count = lot7p_voice_transfer.left;
    lot7p_voice_transfer.block = count;
    lot7p_irq_off();
    if (direction & 1) {
        lot7p_program_voice_dma(0, lot7p_voice_transfer.block,
                                (lot7p_voice_dma_state.control & 2) ? 0x44 : 0x48,
                                lot7p_voice_transfer.page, lot7p_voice_transfer.offset);
        lot7p_write_port_byte(lot7p_voice_select_port, 0x41);
    } else {
        lot7p_program_voice_dma(1, lot7p_voice_transfer.block, 0x44,
                                lot7p_voice_transfer.page, lot7p_voice_transfer.offset);
        lot7p_write_port_byte(lot7p_voice_select_port, 0x49);
    }
    lot7p_write_port_byte(lot7p_voice_data_port, lot7p_voice_dma_state.control);
    lot7p_voice_io_delay();
    lot7p_irq_restore();
    lot7p_voice_transfer.left -= count;
    lot7p_voice_transfer.offset += count;
    lot7p_voice_transfer.page++;
    return 1;
}

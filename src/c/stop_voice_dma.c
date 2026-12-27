#include "voiceio.h"
#include "voiceirq.h"

extern volatile unsigned long lot7p_voice_busy;

#pragma pack(1)
struct voice_dma_state {
    unsigned char control;
    unsigned short flags;
};
#pragma pack()
typedef char dma_layout[sizeof(struct voice_dma_state) == 3 ? 1 : -1];
extern volatile struct voice_dma_state lot7p_voice_dma_state;

void lot7p_mask_voice_dma(unsigned);
#pragma aux lot7p_mask_voice_dma parm [eax] modify exact [eax]

void lot7p_stop_voice_dma(void)
{
    lot7p_irq_off();
    if (lot7p_voice_busy) {
        lot7p_voice_busy = 0;
        if (lot7p_voice_dma_state.flags & 1)
            lot7p_mask_voice_dma(0);
        else
            lot7p_mask_voice_dma(1);

        /* Clear bits 0 and 5 in both DMA control registers. */
        lot7p_voice_dma_state.control &= 0xde;
        lot7p_write_port_byte(lot7p_voice_select_port, 0x41);
        lot7p_write_port_byte(lot7p_voice_data_port, lot7p_voice_dma_state.control);
        lot7p_write_port_byte(lot7p_voice_select_port, 0x49);
        lot7p_write_port_byte(lot7p_voice_data_port, lot7p_voice_dma_state.control);
    }
    lot7p_irq_restore();
}

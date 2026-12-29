#include "gameaud.h"

extern unsigned lot7p_read_port_byte(unsigned);
#pragma aux lot7p_read_port_byte parm [eax] value [eax] modify exact [eax]
extern void lot7p_acknowledge_audio_interrupt(void);
#pragma aux lot7p_acknowledge_audio_interrupt aborts modify exact []

/* Advance to the next physical DMA page. The driver compares signed
   addresses, even though page arithmetic wraps at 32 bits. */
void __interrupt lot7p_audio_interrupt(void)
{
    lot7p_audio_dma_cursor = (lot7p_audio_dma_cursor + 65536U) & 0xffff0000U;
    if ((int)lot7p_audio_dma_cursor < (int)lot7p_audio_dma_end) {
        if ((lot7p_audio_dma_cursor & 0xffff0000U) == (lot7p_audio_dma_end & 0xffff0000U))
            lot7p_program_audio_dma(lot7p_audio_dma_cursor, lot7p_audio_dma_end - lot7p_audio_dma_cursor);
        else
            lot7p_program_audio_dma(lot7p_audio_dma_cursor, 65536U);
    } else {
        /* Play one half while mixing the next into the other half. */
        lot7p_begin_audio_dma(lot7p_audio_current_buffer, 256);
        lot7p_audio_current_buffer ^= lot7p_audio_buffer_xor;
        lot7p_mix_audio_samples((unsigned char *)lot7p_audio_current_buffer, 256);
    }

    /* The status read acknowledges the DSP. The shared serial IRQ
       epilogue acknowledges the PIC and restores the interrupt frame. */
    lot7p_read_port_byte(lot7p_dsp_base_port + 14);
    lot7p_acknowledge_audio_interrupt();
}

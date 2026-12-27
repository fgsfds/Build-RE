/* Adapted from Deer-RE GF1INIT. See LICENSES/README.md. */
#include "voiceio.h"
#include "gf1irq.h"
#include "gf1drv.h"

extern unsigned short lot7p_mixer_port, lot7p_control_port, lot7p_irq_dma_port;

void lot7p_set_voice_interface(void);
extern void lot7p_ramp_down_voices(void);
extern void lot7p_voice_io_delay(void);
extern unsigned lot7p_read_port_word(unsigned);

void lot7p_set_voice_interface(void)
{
    unsigned char irq, dma, input;
    unsigned output;

    /* Bit 6 selects a shared line. Separate lines use two 3-bit selectors. */
    irq = lot7p_irq_latch[lot7p_gf1_irq];
    if (lot7p_gf1_irq == lot7p_midi_irq)
        irq |= 0x40;
    else
        irq |= lot7p_irq_latch[lot7p_midi_irq] << 3;
    output = lot7p_voice_selector_first;
    input = lot7p_voice_selector_second;
    dma = lot7p_voice_index_bytes[output];
    if ((unsigned char)output == input)
        dma |= 0x40;
    else
        dma |= lot7p_voice_index_bytes[input] << 3;
    lot7p_irq_off();
    lot7p_write_port_byte(lot7p_control_port, 5);
    lot7p_write_port_byte(lot7p_mixer_port, lot7p_mixer_mask);
    lot7p_write_port_byte(lot7p_irq_dma_port, 0);
    lot7p_write_port_byte(lot7p_control_port, 0);
    lot7p_write_port_byte(lot7p_mixer_port, lot7p_mixer_mask);
    lot7p_write_port_byte(lot7p_irq_dma_port, (unsigned char)(dma | 0x80));
    lot7p_write_port_byte(lot7p_mixer_port, (unsigned char)(lot7p_mixer_mask | 0x40));
    lot7p_write_port_byte(lot7p_irq_dma_port, irq);
    lot7p_write_port_byte(lot7p_mixer_port, lot7p_mixer_mask);
    lot7p_write_port_byte(lot7p_irq_dma_port, dma);
    lot7p_write_port_byte(lot7p_mixer_port, (unsigned char)(lot7p_mixer_mask | 0x40));
    lot7p_write_port_byte(lot7p_irq_dma_port, irq);
    lot7p_write_port_byte(lot7p_control_port, 0);
    lot7p_mixer_mask |= 8;
    lot7p_write_port_byte(lot7p_mixer_port, lot7p_mixer_mask);
    lot7p_write_port_byte(lot7p_control_port, 0);
    lot7p_irq_restore();
}

void lot7p_set_voice_interface_end(void) {}

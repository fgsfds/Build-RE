/* Adapted from Deer-RE GF1INIT. See LICENSES/README.md. */
#include "voiceio.h"
#include "gf1card.h"

/* Disable the three interrupt sources and drain the voice requests. */
void lot7p_clear_voice_interrupts(void)
{
    int i;

    lot7p_write_port_byte(lot7p_voice_select_port, DMA_CONTROL);
    lot7p_write_port_byte(lot7p_voice_data_port, 0);
    lot7p_write_port_byte(lot7p_voice_select_port, TIMER_CONTROL);
    lot7p_write_port_byte(lot7p_voice_data_port, 0);
    lot7p_write_port_byte(lot7p_voice_select_port, SAMPLE_CONTROL);
    lot7p_write_port_byte(lot7p_voice_data_port, 0);
    lot7p_read_port_byte(lot7p_voice_status_port);
    lot7p_write_port_byte(lot7p_voice_select_port, DMA_CONTROL);
    lot7p_read_port_byte(lot7p_voice_data_port);
    lot7p_write_port_byte(lot7p_voice_select_port, SAMPLE_CONTROL);
    lot7p_read_port_byte(lot7p_voice_data_port);
    lot7p_write_port_byte(lot7p_voice_select_port, IRQ_SOURCE);
    for (i = 0; i < 32; i++)
        lot7p_read_port_byte(lot7p_voice_data_port);
}

void lot7p_clear_voice_interrupts_end(void) {}

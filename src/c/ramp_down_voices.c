/* Adapted from Deer-RE GF1INIT. See LICENSES/README.md. */
#include "voiceio.h"
#include "gf1irq.h"
#include "gf1card.h"

/* Start all volume ramps before waiting for any one voice to stop. */
void lot7p_ramp_down_voices(void)
{
    unsigned short i;

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    for (i = 0; i < lot7p_voice_count; i++) {
        lot7p_write_port_byte(lot7p_voice_page_port, i);
        lot7p_write_port_byte(lot7p_voice_select_port, RAMP_CONTROL);
        lot7p_write_port_byte(lot7p_voice_data_port, 3);
        lot7p_voice_io_delay();
        lot7p_write_port_byte(lot7p_voice_data_port, 3);
        lot7p_voice_io_delay();
        lot7p_write_port_byte(lot7p_voice_select_port, READ_VOLUME);
        if ((lot7p_read_port_word(lot7p_voice_address_port) >> 8) > 5) {
            lot7p_write_port_byte(lot7p_voice_select_port, RAMP_START);
            lot7p_write_port_byte(lot7p_voice_data_port, 5);
            lot7p_write_port_byte(lot7p_voice_select_port, RAMP_RATE);
            lot7p_write_port_byte(lot7p_voice_data_port, 1);
            lot7p_write_port_byte(lot7p_voice_select_port, RAMP_CONTROL);
            lot7p_write_port_byte(lot7p_voice_data_port, 0x40);
        }
    }
    for (i = 0; i < lot7p_voice_count; i++) {
        lot7p_write_port_byte(lot7p_voice_page_port, i);
        do {
            lot7p_write_port_byte(lot7p_voice_select_port, READ_RAMP);
        } while (!(lot7p_read_port_byte(lot7p_voice_data_port) & 3));
        lot7p_write_port_byte(lot7p_voice_select_port, VOICE_CONTROL);
        lot7p_write_port_byte(lot7p_voice_data_port, 3);
        lot7p_voice_io_delay();
        lot7p_write_port_byte(lot7p_voice_data_port, 3);
    }
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
}

void lot7p_ramp_down_voices_end(void) {}

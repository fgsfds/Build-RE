/* Adapted from Deer-RE GF1INIT. See LICENSES/README.md. */
#include "voiceio.h"
#include "gf1irq.h"
#include "gf1card.h"

/* Keep the page iterator in CX across port writes and delay calls. */
extern unsigned short page_number(unsigned short);
#pragma aux page_number = parm [cx] value [cx] modify exact []

void lot7p_reset_voice_card(int voices)
{
    unsigned short i;

    if (voices < 14)
        voices = 14;
    if (voices > 32)
        voices = 32;
    lot7p_irq_off();
    /* Reset every voice before selecting the requested playback count. */
    lot7p_voice_count = 32;
    lot7p_write_port_byte(lot7p_voice_select_port, MASTER_RESET);
    lot7p_write_port_byte(lot7p_voice_data_port, 0);
    lot7p_voice_io_delay();
    lot7p_voice_io_delay();
    lot7p_write_port_byte(lot7p_voice_select_port, MASTER_RESET);
    lot7p_write_port_byte(lot7p_voice_data_port, 1);
    lot7p_voice_io_delay();
    lot7p_voice_io_delay();
    lot7p_write_port_byte(lot7p_voice_select_port, ACTIVE_VOICES);
    lot7p_write_port_byte(lot7p_voice_data_port, (unsigned char)((lot7p_voice_count - 1) | 0xc0));
    lot7p_clear_voice_interrupts();
    for (i = 0; i < lot7p_voice_count; i = page_number(i + 1)) {
        lot7p_write_port_byte(lot7p_voice_page_port, i);
        lot7p_write_port_byte(lot7p_voice_select_port, VOICE_CONTROL);
        lot7p_write_port_byte(lot7p_voice_data_port, 3);
        lot7p_voice_io_delay();
        lot7p_write_port_byte(lot7p_voice_data_port, 3);
        lot7p_write_port_byte(lot7p_voice_select_port, RAMP_CONTROL);
        lot7p_write_port_byte(lot7p_voice_data_port, 3);
        lot7p_voice_io_delay();
        lot7p_write_port_byte(lot7p_voice_data_port, 3);
        lot7p_write_port_byte(lot7p_voice_select_port, START_HIGH);
        lot7p_write_port_word(lot7p_voice_address_port, 0);
        lot7p_write_port_byte(lot7p_voice_select_port, START_LOW);
        lot7p_write_port_word(lot7p_voice_address_port, 0);
        lot7p_write_port_byte(lot7p_voice_select_port, END_HIGH);
        lot7p_write_port_word(lot7p_voice_address_port, 0);
        lot7p_write_port_byte(lot7p_voice_select_port, END_LOW);
        lot7p_write_port_word(lot7p_voice_address_port, 0);
        lot7p_write_port_byte(lot7p_voice_select_port, RAMP_RATE);
        lot7p_write_port_byte(lot7p_voice_data_port, 0x3f);
        lot7p_write_port_byte(lot7p_voice_select_port, RAMP_START);
        lot7p_write_port_byte(lot7p_voice_data_port, 5);
        lot7p_write_port_byte(lot7p_voice_select_port, RAMP_END);
        lot7p_write_port_byte(lot7p_voice_data_port, 0xfb);
        lot7p_write_port_byte(lot7p_voice_select_port, VOICE_VOLUME);
        lot7p_write_port_word(lot7p_voice_address_port, 0x500);
        lot7p_write_port_byte(lot7p_voice_select_port, CURRENT_HIGH);
        lot7p_write_port_word(lot7p_voice_address_port, 0);
        lot7p_write_port_byte(lot7p_voice_select_port, CURRENT_LOW);
        lot7p_write_port_word(lot7p_voice_address_port, 0x6000);
    }
    lot7p_clear_voice_interrupts();
    lot7p_voice_count = voices;
    lot7p_write_port_byte(lot7p_voice_select_port, ACTIVE_VOICES);
    lot7p_write_port_byte(lot7p_voice_data_port, (unsigned char)((lot7p_voice_count - 1) | 0xc0));
    lot7p_clear_voice_interrupts();
    lot7p_write_port_byte(lot7p_voice_select_port, MASTER_RESET);
    lot7p_write_port_byte(lot7p_voice_data_port, 7);
    lot7p_voice_io_delay();
    lot7p_voice_io_delay();
    lot7p_irq_restore();
}

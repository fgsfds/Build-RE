#include "voiceio.h"
#include "voiceirq.h"

/* Read one byte from the voice card's 24-bit memory address. */
unsigned char lot7p_voice_read(unsigned address)
{
    unsigned result;

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    lot7p_write_port_byte(lot7p_voice_select_port, 0x43);
    lot7p_write_port_word(lot7p_voice_address_port, address);
    lot7p_write_port_byte(lot7p_voice_select_port, 0x44);
    lot7p_write_port_byte(lot7p_voice_data_port,
                          (unsigned char)((address_bits(address) >> 16) & 0xffu));
    result = lot7p_read_port_byte(lot7p_voice_value_port);
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
    return (unsigned char)result;
}

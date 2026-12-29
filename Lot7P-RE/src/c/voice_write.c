#include "voiceio.h"
#include "voiceirq.h"

unsigned char sample_reg(unsigned char);
#pragma aux sample_reg = parm [cl] value [cl] modify exact []

/* The low byte survives register selection and both address writes in CL. */
void lot7p_voice_write(unsigned address, unsigned value)
{
    unsigned char sample = sample_reg((unsigned char)value);

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    lot7p_write_port_byte(lot7p_voice_select_port, 0x43);
    lot7p_write_port_word(lot7p_voice_address_port, address);
    lot7p_write_port_byte(lot7p_voice_select_port, 0x44);
    lot7p_write_port_byte(lot7p_voice_data_port,
                          (unsigned char)((address_bits(address) >> 16) & 0xffu));
    lot7p_write_port_byte(lot7p_voice_value_port, sample);
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
}

/* Preserve the original two bytes of function alignment. */
void lot7p_voice_write_tail(void) {}

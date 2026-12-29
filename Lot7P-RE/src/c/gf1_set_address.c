#include "voiceio.h"
#include "voiceirq.h"

/* Select a voice, then write the high 13 bits followed by the low
   seven bits in the upper end of the data word. */
void lot7p_gf1_set_address(int voice, unsigned long addr, int low_reg, int high_reg)
{
    unsigned short high, low;

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    high = (addr >> 7) & 0x1fff;
    low = (addr & 0x7f) << 9;
    lot7p_write_port_byte(lot7p_voice_page_port, voice);
    lot7p_write_port_byte(lot7p_voice_select_port, high_reg);
    lot7p_write_port_word(lot7p_voice_address_port, high);
    lot7p_write_port_byte(lot7p_voice_select_port, low_reg);
    lot7p_write_port_word(lot7p_voice_address_port, low);
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
}

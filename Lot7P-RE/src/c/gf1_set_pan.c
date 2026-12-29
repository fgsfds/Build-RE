#include "voiceio.h"
#include "voiceirq.h"

void lot7p_gf1_set_pan(unsigned short voice, unsigned short position)
{
    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    lot7p_write_port_byte(lot7p_voice_page_port, voice);
    lot7p_write_port_byte(lot7p_voice_select_port, 12);
    lot7p_write_port_byte(lot7p_voice_data_port, position);
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
}

/* Supply the original three bytes of function alignment. */
void lot7p_pan_end(void) {}

#include "voiceio.h"
#include "voiceirq.h"
#include "gfvoice.h"

extern volatile unsigned short lot7p_voice_count;
extern unsigned short lot7p_gf1_rates[33];

/* Keep the step in SI until the port is selected. */
extern unsigned short pitch(unsigned short);
#pragma aux pitch = parm [si] value [si] modify exact []

void lot7p_update_frequency(int voice, unsigned hz)
{
    struct gf1_voice *v = &lot7p_voice_records[voice];
    unsigned short step;

    /* Round to the nearest step before doubling. The two rate reads
       use the current voice count independently. */
    step = (unsigned short)(((lot7p_gf1_rates[lot7p_voice_count] >> 1) + (hz << 9)) /
                            lot7p_gf1_rates[lot7p_voice_count]) << 1;

    step = pitch(step);
    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    lot7p_write_port_byte(lot7p_voice_page_port, voice);
    lot7p_write_port_byte(lot7p_voice_select_port, 1);
    lot7p_write_port_word(lot7p_voice_address_port, step);
    if (v->flags & 8) {
        lot7p_write_port_byte(lot7p_voice_page_port, v->partner.all >> 16);
        lot7p_write_port_byte(lot7p_voice_select_port, 1);
        lot7p_write_port_word(lot7p_voice_address_port, step);
    }
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
}

/* Retain the original function alignment. */
void lot7p_update_frequency_end(void) {}

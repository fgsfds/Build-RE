#include "voiceio.h"
#include "gfvoice.h"

extern void lot7p_voice_io_delay(void);

void lot7p_update_voice_control(int voice, int irq)
{
    struct gf1_voice *v = &lot7p_voice_records[voice];
    unsigned char control = v->control;
    unsigned current;

    /* Latch each control byte twice, separated by the I/O delay.
       A paired voice receives the saved control byte without the
       additional interrupt request. */
    lot7p_write_port_byte(lot7p_voice_page_port, voice);
    lot7p_write_port_byte(lot7p_voice_select_port, 13);
    lot7p_write_port_byte(lot7p_voice_data_port, v->partner.parts.ramp);
    lot7p_voice_io_delay();
    lot7p_write_port_byte(lot7p_voice_data_port, v->partner.parts.ramp);
    lot7p_write_port_byte(lot7p_voice_select_port, 0);
    if (irq) {
        current = control | 0x20;
        lot7p_write_port_byte(lot7p_voice_data_port, current);
    } else {
        current = control;
        lot7p_write_port_byte(lot7p_voice_data_port, current);
    }
    lot7p_voice_io_delay();
    lot7p_write_port_byte(lot7p_voice_data_port, current);
    if (v->flags & 8) {
        lot7p_write_port_byte(lot7p_voice_page_port, v->partner.all >> 16);
        lot7p_write_port_byte(lot7p_voice_select_port, 13);
        lot7p_write_port_byte(lot7p_voice_data_port, v->partner.parts.ramp);
        lot7p_voice_io_delay();
        lot7p_write_port_byte(lot7p_voice_data_port, v->partner.parts.ramp);
        lot7p_write_port_byte(lot7p_voice_select_port, 0);
        lot7p_write_port_byte(lot7p_voice_data_port, control);
        lot7p_voice_io_delay();
        lot7p_write_port_byte(lot7p_voice_data_port, control);
    }
}

/* Retain the original function alignment. */
void lot7p_update_voice_control_end(void) {}

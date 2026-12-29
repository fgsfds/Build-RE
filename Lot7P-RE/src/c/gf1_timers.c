/* Adapted from Deer-RE's Gravis TIMER member. See LICENSES/README.md. */
#include "voiceio.h"
#include "voiceirq.h"

/* Preserve a failed registration's result in EBX across the exit. */
#pragma aux lot7p_leave_voice_critical modify exact [eax edx]

/* Register 45h holds the enable bits in positions 2 and 3. The
   AdLib mask uses bits 0 and 1. Only enable writes port register 4. */
extern unsigned char lot7p_timer_init_data;
extern unsigned short lot7p_timer_control, lot7p_timer_data;
extern int lot7p_timer_mask;
extern unsigned char lot7p_adlib_control;
extern int lot7p_voice_support_35684(unsigned, unsigned);

int lot7p_gf1_timer_init(void)
{
    lot7p_timer_init_data = 1;
    lot7p_timer_mask = 0;
    lot7p_adlib_control = 0;
    return 0;
}

int lot7p_gf1_enable_timer2(unsigned handler, int ticks)
{
    int result;

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    result = lot7p_voice_support_35684(2, handler);
    if (result) {
        lot7p_leave_voice_critical();
        lot7p_irq_restore();
        return result;
    }
    lot7p_write_port_byte(lot7p_voice_select_port, 0x47);
    lot7p_write_port_byte(lot7p_voice_data_port, ticks);
    lot7p_adlib_control |= 8;
    lot7p_write_port_byte(lot7p_voice_select_port, 0x45);
    lot7p_write_port_byte(lot7p_voice_data_port, lot7p_adlib_control);
    lot7p_timer_mask |= 2;
    lot7p_write_port_byte(lot7p_timer_control, 4);
    lot7p_write_port_byte(lot7p_timer_data, lot7p_timer_mask);
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
    return 0;
}

int lot7p_gf1_enable_timer1(unsigned handler, int ticks)
{
    int result;

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    result = lot7p_voice_support_35684(1, handler);
    if (result) {
        lot7p_leave_voice_critical();
        lot7p_irq_restore();
        return result;
    }
    lot7p_write_port_byte(lot7p_voice_select_port, 0x46);
    lot7p_write_port_byte(lot7p_voice_data_port, ticks);
    lot7p_adlib_control |= 4;
    lot7p_write_port_byte(lot7p_voice_select_port, 0x45);
    lot7p_write_port_byte(lot7p_voice_data_port, lot7p_adlib_control);
    lot7p_timer_mask |= 1;
    lot7p_write_port_byte(lot7p_timer_control, 4);
    lot7p_write_port_byte(lot7p_timer_data, lot7p_timer_mask);
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
    return 0;
}

void lot7p_gf1_disable_timer1(void)
{
    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    lot7p_voice_support_35684(1, 0);
    lot7p_adlib_control &= ~4;
    lot7p_timer_mask &= ~1;
    lot7p_write_port_byte(lot7p_voice_select_port, 0x45);
    lot7p_write_port_byte(lot7p_voice_data_port, lot7p_adlib_control);
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
}

void lot7p_gf1_disable_timer2(void)
{
    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    lot7p_voice_support_35684(2, 0);
    lot7p_adlib_control &= ~8;
    lot7p_timer_mask &= ~2;
    lot7p_write_port_byte(lot7p_voice_select_port, 0x45);
    lot7p_write_port_byte(lot7p_voice_data_port, lot7p_adlib_control);
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
}

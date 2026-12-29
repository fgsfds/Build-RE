/* Recovered from the Gravis TIMER member of Deer 1.06 AUDIO_WF.LIB. */
#include "gf1drv.h"

extern unsigned char gf1_timer_init_data;
extern unsigned short gf1_timer_control, gf1_timer_data;

/* The GF1 enables use bits 2 and 3 of register 45h. The AdLib timer
 * mask mirrors them in bits 0 and 1 of timer register 4. */
static int adlib_timer_mask;

int gf1_timer_init(void)
{
    gf1_timer_init_data = 1;
    adlib_timer_mask = 0;
    gf1_adlib_control_byte = 0;
    return 0;
}

int gf1_enable_timer2(gf1_timer_handler handler, int ticks)
{
    int result;

    save_flags();
    gf1_enter1();
    result = gf1_add_timer_handler(2, handler);
    if (result) {
        gf1_leave();
        restore_flags();
        return result;
    }
    outp(gf1_register_select, 0x47);
    outp(gf1_data_high, ticks);
    gf1_adlib_control_byte |= 8;
    outp(gf1_register_select, 0x45);
    outp(gf1_data_high, gf1_adlib_control_byte);
    adlib_timer_mask |= 2;
    outp(gf1_timer_control, 4);
    outp(gf1_timer_data, adlib_timer_mask);
    gf1_leave();
    restore_flags();
    return 0;
}

int gf1_enable_timer1(gf1_timer_handler handler, int ticks)
{
    int result;

    save_flags();
    gf1_enter1();
    result = gf1_add_timer_handler(1, handler);
    if (result) {
        gf1_leave();
        restore_flags();
        return result;
    }
    outp(gf1_register_select, 0x46);
    outp(gf1_data_high, ticks);
    gf1_adlib_control_byte |= 4;
    outp(gf1_register_select, 0x45);
    outp(gf1_data_high, gf1_adlib_control_byte);
    adlib_timer_mask |= 1;
    outp(gf1_timer_control, 4);
    outp(gf1_timer_data, adlib_timer_mask);
    gf1_leave();
    restore_flags();
    return 0;
}

void gf1_disable_timer1(void)
{
    save_flags();
    gf1_enter1();
    gf1_add_timer_handler(1, 0);
    gf1_adlib_control_byte &= ~4;
    adlib_timer_mask &= ~1;
    outp(gf1_register_select, 0x45);
    outp(gf1_data_high, gf1_adlib_control_byte);
    gf1_leave();
    restore_flags();
}

void gf1_disable_timer2(void)
{
    save_flags();
    gf1_enter1();
    gf1_add_timer_handler(2, 0);
    gf1_adlib_control_byte &= ~8;
    adlib_timer_mask &= ~2;
    outp(gf1_register_select, 0x45);
    outp(gf1_data_high, gf1_adlib_control_byte);
    gf1_leave();
    restore_flags();
}

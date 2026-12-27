#include "gf1drv.h"
#include "gf1play.h"
#include "gf1lock.h"

void gf1_pause_digital(int voice)
{
    save_flags();
    gf1_enter1();
    dig_voice_status[voice].state_low &= ~VOICE_MODE;
    dig_voice_status[voice].state_low |= 3;
    outp(gf1_page_register, voice);
    dig_voice_status[voice].control |= 3;
    dig_change_voice(voice, 0);
    gf1_leave();
    restore_flags();
}

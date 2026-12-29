#include "voiceio.h"
#include "voiceirq.h"
#include "gfvoice.h"

extern void lot7p_voice_io_delay(void);
extern unsigned lot7p_read_port_word(unsigned);
#pragma aux lot7p_read_port_word parm [eax] value [eax] modify exact [eax]

#define RAMP v->partner.parts.ramp
#define SELECT(r) lot7p_write_port_byte(lot7p_voice_select_port, (r))
#define DATA(n) lot7p_write_port_byte(lot7p_voice_data_port, (n))

/* Keep the shifted readback in EAX. The three ramp updates use
   separate byte registers. None of these contracts emits instructions. */
extern unsigned read_volume(unsigned);
#pragma aux read_volume = parm [eax] value [eax] modify exact []
extern unsigned char ramp_down(unsigned char);
#pragma aux ramp_down = parm [dl] value [dl] modify exact []
extern unsigned char ramp_up(unsigned char);
#pragma aux ramp_up = parm [dh] value [dh] modify exact []
extern unsigned char ramp_hold(unsigned char);
#pragma aux ramp_hold = parm [ah] value [ah] modify exact []

void lot7p_apply_volume(struct gf1_voice *v, unsigned short voice, unsigned short level)
{
    unsigned short current;
    unsigned prev;

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    lot7p_write_port_byte(lot7p_voice_page_port, voice);
    /* Halt the ramp before reading the current volume. */
    SELECT(13);
    RAMP = ramp_hold(RAMP) & ~3;
    DATA(RAMP | 3);
    lot7p_voice_io_delay();
    DATA(RAMP | 3);
    SELECT(0x89);
    current = read_volume((unsigned short)lot7p_read_port_word(lot7p_voice_address_port) >> 4);
    SELECT(6);
    DATA(7);

    /* Select a 16-step boundary within the safe ramp range. */
    level &= 0xff0;
    if (level < 0x50)
        level = 0x50;
    if (level > 0xfb0)
        level = 0xfb0;
    current &= 0xff0;
    prev = current;
    if (prev > level) {
        RAMP = ramp_down(RAMP) | 0x40;
        SELECT(7);
        DATA(level >> 4);
        SELECT(8);
        DATA(0xfb);
        SELECT(13);
    } else if (prev < level) {
        RAMP = ramp_up(RAMP) & ~0x40;
        SELECT(7);
        DATA(5);
        SELECT(8);
        DATA(level >> 4);
        SELECT(13);
    }
    DATA(RAMP);
    lot7p_voice_io_delay();
    DATA(RAMP);
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
}

/* Retain the original function alignment. */
void lot7p_apply_volume_end(void) {}

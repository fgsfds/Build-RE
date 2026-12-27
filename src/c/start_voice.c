#include "voiceirq.h"
#include "gfvoice.h"

extern unsigned long lot7p_voice_support_35a80(unsigned long);

/* Register contracts only. Release EDX after indexing the buffer so
   the flags load stays after the address load. Keep the old low
   status byte in BL and the new one in BH without touching its high byte. */
extern unsigned char current(unsigned char);
#pragma aux current = parm [bl] value [bl] modify exact []
extern unsigned char active(unsigned char);
#pragma aux active = parm [bh] value [bh] modify exact []
extern unsigned char mode(unsigned char);
#pragma aux mode = parm [dl] value [dl] modify exact []
extern unsigned char control(unsigned char);
#pragma aux control = parm [dh] value [dh] modify exact []
void release_buffer_index(void);
#pragma aux release_buffer_index = modify exact [edx]

void lot7p_start_voice(int voice)
{
    struct gf1_voice *v = &lot7p_voice_records[voice];
    unsigned long address;
    unsigned char state;

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    if ((v->state & 3) == 2) {
        /* Convert byte addresses for word samples within the bank. */
        address = v->buffers[v->current].address;
        release_buffer_index();
        if (!(mode(v->flags) & 1))
            address = lot7p_voice_support_35a80(address);
        lot7p_write_voice_addresses(voice, address, 11, 10);
    }
    v->control = control(v->control) & ~3;
    lot7p_update_voice_control(voice, 1);
    state = *(unsigned char *)&v->state;
    state = current(state & ~3);
    *(unsigned char *)&v->state = active(state) | 1;
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
}

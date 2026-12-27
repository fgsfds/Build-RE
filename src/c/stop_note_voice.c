/* Adapted from Deer-RE GF1NOTE. See LICENSES/README.md. */
#include "voiceirq.h"
#include "voiceio.h"
#include "gf1note.h"

#define ENTER() do { lot7p_irq_off(); lot7p_increment_voice_critical_depth(); } while (0)
#define LEAVE() do { lot7p_leave_voice_critical(); lot7p_irq_restore(); } while (0)
#define SELECT(r) lot7p_write_port_byte(lot7p_voice_select_port, (r))
#define WRITE(r, x) do { SELECT(r); lot7p_write_port_byte(lot7p_voice_data_port, (x)); } while (0)
/* GF1 control changes require a second data write after the delay. */
#define LATCH(r, x) do { WRITE(r, x); lot7p_voice_io_delay(); lot7p_write_port_byte(lot7p_voice_data_port, (x)); } while (0)

extern unsigned lot7p_read_port_word(unsigned);

void lot7p_stop_note_voice(int voice)
{
    struct note_voice *v;

    ENTER();
    v = &lot7p_note_voices[voice];
    if (v->flags & ACTIVE) {
        v->flags &= 0xf1;
        v->flags |= 12;
        lot7p_write_port_byte(lot7p_voice_page_port, voice);
        LATCH(13, 3);
        SELECT(0x89);
        if ((lot7p_read_port_word(lot7p_voice_address_port) >> 8) > 5) {
            v->ramp = 64;
            WRITE(7, 5);
            WRITE(6, 63);
            LATCH(13, v->ramp);
        }
    }
    LEAVE();
}

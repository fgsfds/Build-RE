/* Adapted from Deer-RE GF1NOTE. See LICENSES/README.md. */
#include "voiceirq.h"
#include "voiceio.h"
#include "gf1note.h"

#define ENTER() do { lot7p_irq_off(); lot7p_increment_voice_critical_depth(); } while (0)
#define LEAVE() do { lot7p_leave_voice_critical(); lot7p_irq_restore(); } while (0)
#define SELECT(r) lot7p_write_port_byte(lot7p_voice_select_port, (r))

short lot7p_note_voice_active(int voice)
{
    struct note_voice *v = &lot7p_note_voices[voice];

    ENTER();
    if (v->flags & ACTIVE) {
        lot7p_write_port_byte(lot7p_voice_page_port, voice);
        SELECT(0x8d);
        if (!(lot7p_read_port_byte(lot7p_voice_data_port) & 3)) {
            LEAVE();
            return 1;
        }
        SELECT(0x80);
        if (!(lot7p_read_port_byte(lot7p_voice_data_port) & 3)) {
            LEAVE();
            return 1;
        }
    }
    LEAVE();
    return 0;
}

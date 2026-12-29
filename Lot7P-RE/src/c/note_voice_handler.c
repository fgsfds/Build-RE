/* Adapted from Deer-RE GF1NOTE. See LICENSES/README.md. */
#include "voiceio.h"
#include "gf1note.h"

#define SELECT(r) lot7p_write_port_byte(lot7p_voice_select_port, (r))
#define WRITE(r, x) do { SELECT(r); lot7p_write_port_byte(lot7p_voice_data_port, (x)); } while (0)
/* GF1 control changes require a second data write after the delay. */
#define LATCH(r, x) do { WRITE(r, x); lot7p_voice_io_delay(); lot7p_write_port_byte(lot7p_voice_data_port, (x)); } while (0)

int lot7p_note_voice_handler(int voice)
{
    struct note_voice *v = &lot7p_note_voices[voice];

    if (v->flags & ACTIVE) {
        /* Clear the wave interrupt and its pending bit, then latch both writes. */
        v->control &= 0x5f;
        lot7p_write_port_byte(lot7p_voice_page_port, voice);
        LATCH(0, v->control);
        if ((v->flags & 8) && v->envelope_step) {
            lot7p_stop_note_voice(voice);
            lot7p_wait_note_voice(voice);
        }
        return 1;
    }
    return 0;
}

/* Supply the alignment before the next procedure. */
void lot7p_note_voice_handler_end(void) {}

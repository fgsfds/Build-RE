/* Adapted from Deer-RE GF1NOTE. See LICENSES/README.md. */
#include "voiceirq.h"
#include "voiceio.h"
#include "gf1note.h"
#include "gfscan.h"

#define ENTER() do { lot7p_irq_off(); lot7p_increment_voice_critical_depth(); } while (0)
#define LEAVE() do { lot7p_leave_voice_critical(); lot7p_irq_restore(); } while (0)
#define SELECT(r) lot7p_write_port_byte(lot7p_voice_select_port, (r))
#define WRITE(r, x) do { SELECT(r); lot7p_write_port_byte(lot7p_voice_data_port, (x)); } while (0)

void lot7p_set_channel_balance(int balance, int channel)
{
    unsigned i;
    struct note_voice *v;

    /* The controller reset path passes -1 for the channel. Preserve
     * the driver's flat address calculation even in that case. */
    unsigned offset = (unsigned)channel * sizeof(struct channel);

    /* Reset stores the neutral position without touching active voices. */
    if (balance == -1) {
        ((struct channel *)((unsigned long)lot7p_note_channels + offset))->balance = 16;
    } else {
        balance >>= 3;
        ((struct channel *)((unsigned long)lot7p_note_channels + offset))->balance = balance;
        ENTER();
        for (i = 0, v = lot7p_note_voices; i < lot7p_voice_count; ++i, ++v) {
            if ((v->flags & ACTIVE) && v->channel == (unsigned char)channel) {
                lot7p_write_port_byte(lot7p_voice_page_port, i);
                WRITE(12, balance);
            }
            v = current_voice(v);
            i = voice_index(i);
        }
        LEAVE();
    }
}

/* Keep the three-byte alignment after the return. */
void lot7p_balance_end(void) {}

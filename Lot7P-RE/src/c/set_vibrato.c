/* Adapted from Deer-RE GF1NOTE. See LICENSES/README.md. */
#include "voiceirq.h"
#include "gf1note.h"

#define ENTER() do { lot7p_irq_off(); lot7p_increment_voice_critical_depth(); } while (0)
#define LEAVE() do { lot7p_leave_voice_critical(); lot7p_irq_restore(); } while (0)

extern int lot7p_register_music_callback(void);
extern void lot7p_music_operation_320a8(void);

/* No instructions are emitted for these register constraints. When
   zero turns off the channel effect, the binary copies the incoming BL
   to the rate byte. The test result in AL is masked before the call. */
unsigned int test_result(unsigned char);
#pragma aux test_result = parm nomemory [al] value [eax] modify exact nomemory []
unsigned char in_dl(unsigned char);
#pragma aux in_dl = parm nomemory [dl] value [dl] modify exact nomemory []
int in_ecx(int);
#pragma aux in_ecx = parm nomemory [ecx] value [ecx] modify exact nomemory []
int in_edx(int);
#pragma aux in_edx = parm nomemory [edx] value [edx] modify exact nomemory []
int in_eax(int);
#pragma aux in_eax = parm nomemory [eax] value [eax] modify exact nomemory []
unsigned entry_rate(void);
#pragma aux entry_rate = value [ebx] modify exact nomemory []

void lot7p_set_vibrato(int channel, int amount)
{
    struct channel *ch;
    struct note_voice *v;
    int rate = entry_rate();
    int was_on, now_on;
    unsigned i;
    struct {
        int channel;
        int old_depth;
        volatile int before;
    } saved;
    int depth;

    saved.channel = channel;
    if (!amount)
        depth = 0;
    else {
        depth = in_eax(in_eax(in_ecx((int)((unsigned)amount * 30)) / 128) + 2);
        rate = 200;
    }
    ENTER();
    ch = (struct channel *)((unsigned char *)lot7p_note_channels
                          + in_ecx(in_eax(saved.channel) * sizeof(*ch)));
    ch->vibrato_sweep = 0;
    ch->vibrato_rate = rate;
    i = 0;
    saved.old_depth = ch->vibrato_depth;
    ch->vibrato_depth = depth;
    v = lot7p_note_voices;

    /* A wave can supply its own depth. Update the timer count only
       on transitions between zero and nonzero effective depth. */
    for (; i < lot7p_voice_count; ++i, ++v) {
        if ((v->flags & ACTIVE) && v->channel == in_dl((unsigned char)saved.channel)) {
            was_on = saved.old_depth || v->wave->vibrato_depth;
            now_on = depth || v->wave->vibrato_depth;
            saved.before = was_on != 0;
            if (saved.before ^ in_edx(now_on != 0)) {
                if (now_on && ++lot7p_vibrato_voice_count == 1)
                    lot7p_register_music_callback();
                else if (!now_on && --lot7p_vibrato_voice_count == 0)
                    lot7p_music_operation_320a8();
            }
            if (v->wave->vibrato_depth || ch->vibrato_depth) {
                int channel_depth = in_edx(depth);
                lot7p_calculate_vibrato(i, test_result(!channel_depth) & 255, saved.channel);
            }
        }
    }
    LEAVE();
}

void lot7p_set_vibrato_end(void) {}

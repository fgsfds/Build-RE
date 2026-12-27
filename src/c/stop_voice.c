#include "voiceirq.h"
#include "gfvoice.h"

extern void lot7p_stop_voice_dma(void);
extern void lot7p_release_voice(unsigned);
#pragma aux lot7p_release_voice parm [eax] modify exact [eax]
extern unsigned char lot7p_voice_runtime_flag_0;

/* A user callback can change DS. Reserve EDX for its second argument
   after saving the selector and keep the stack balanced around the call. */
void save_ds(void);
#pragma aux save_ds = "push ds" modify exact [edx]
void restore_ds(void);
#pragma aux restore_ds = "pop ds" modify exact []

typedef void (*voice_event)(int, int, int, int);

void lot7p_stop_voice(int voice)
{
    struct gf1_voice *v = &lot7p_voice_records[voice];

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    if (v->state & 3) {
        if (v->state & 8) {
            lot7p_stop_voice_dma();
            if (lot7p_voice_runtime_flag_0)
                lot7p_voice_runtime_flag_0 = 0;
        }
        v->partner.parts.ramp = 3;
        v->control = 3;
        lot7p_update_voice_control(voice, 0);
        lot7p_apply_volume(v, (unsigned short)voice, 0x50);
        if (v->flags & 8)
            lot7p_apply_volume(v, v->partner.parts.index, 0x50);
        if (v->callback) {
            save_ds();
            ((voice_event)v->callback)(0, voice, 0, 0);
            restore_ds();
        }
        v->state = 0;
        lot7p_release_voice(voice);
        if (v->flags & 8)
            lot7p_release_voice(v->partner.all >> 16);
    }
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
}

/* Retain the original function alignment. */
void lot7p_stop_voice_end(void) {}

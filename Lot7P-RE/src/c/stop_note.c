/* Adapted from Deer-RE GF1NOTE. See LICENSES/README.md. */
#include "voiceirq.h"
#include "gf1note.h"

#define ENTER() do { lot7p_irq_off(); lot7p_increment_voice_critical_depth(); } while (0)
#define LEAVE() do { lot7p_leave_voice_critical(); lot7p_irq_restore(); } while (0)

int in_eax(int);
#pragma aux in_eax = parm nomemory [eax] value [eax] modify exact []
int in_esi(int);
#pragma aux in_esi = parm nomemory [esi] value [esi] modify exact []
int in_ebx(int);
#pragma aux in_ebx = parm nomemory [ebx] value [ebx] modify exact []
int in_ecx(int);
#pragma aux in_ecx = parm nomemory [ecx] value [ecx] modify exact []

void lot7p_stop_note(int voice)
{
    int i, playing, pending;
    unsigned offset;

    /* Start every layer ramp before waiting for any of them. */
    voice = in_ecx(voice);
    ENTER();
    for (i = 0; i < LAYERS; ++i) {
        playing = lot7p_layer_voices[voice][i];
        if (playing != -1)
            lot7p_stop_note_voice(playing);
    }
    for (i = 0; i < LAYERS; ++i) {
        pending = lot7p_layer_voices[voice][i];
        pending = in_ebx(pending);
        if (pending != -1) {
            /* Watcom splits the packed 33-byte stride into 32 + 1. */
            offset = in_eax(pending) * (sizeof(struct note_voice) - 1) + in_esi(pending);
            if (((struct note_voice *)((unsigned char *)&lot7p_note_voices + offset))->flags & ACTIVE)
                lot7p_wait_note_voice(pending);
        }
    }
    LEAVE();
}

/* Supply the alignment before the next procedure. */
void lot7p_stop_note_end(void) {}

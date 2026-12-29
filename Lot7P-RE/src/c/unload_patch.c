/* Adapted from Deer-RE GF1PATCH. See LICENSES/README.md. */
#include "voiceirq.h"
#include "gf1note.h"

extern void lot7p_free_voice_memory(unsigned long);
extern void lot7p_forget_patch(struct patch *);
extern void lot7p_silence_patch_notes(struct patch *);

/* Pin the inner loop variables across the sample release call. */
extern struct patch *patch_ref(struct patch *);
#pragma aux patch_ref = parm [edx] value [edx] modify exact []
extern int wave_index(int);
#pragma aux wave_index = parm [esi] value [esi] modify exact []

void lot7p_unload_patch(struct patch *patch)
{
    int i, j;
    struct wave_struct *wave;

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    lot7p_silence_patch_notes(patch);
    for (i = 0; i < patch->nlayers; ++i) {
        wave = patch->layer[i];
        for (j = 0; j < patch->waves[i]; ++j, ++wave) {
            j = wave_index(j);
            patch = patch_ref(patch);
            if (wave->address) {
                lot7p_free_voice_memory(wave->address);
                wave->address = 0;
            }
        }
    }
    patch->nlayers = 0;
    lot7p_forget_patch(patch);
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
}

void lot7p_unload_patch_end(void) {}

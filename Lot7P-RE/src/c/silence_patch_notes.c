/* Adapted from Deer-RE GF1NOTE. See LICENSES/README.md. */
#include "voiceirq.h"
#include "gf1note.h"

#define ENTER() do { lot7p_irq_off(); lot7p_increment_voice_critical_depth(); } while (0)
#define LEAVE() do { lot7p_leave_voice_critical(); lot7p_irq_restore(); } while (0)

/* These identities emit no instructions. During the stop pass, the
   count stays in ECX and EDI is available for the next voice reload. */
struct note_voice *first_voice(struct note_voice *);
#pragma aux first_voice = parm nomemory [ebx] value [ebx] modify exact nomemory []
int waves_left(int);
#pragma aux waves_left = parm nomemory [ecx] value [ecx] modify exact nomemory []
struct note_voice *advance_voice(struct note_voice *);
#pragma aux advance_voice = parm nomemory [esi] value [esi] modify exact nomemory []
struct wave_struct *current_wave(struct wave_struct *);
#pragma aux current_wave = parm nomemory [esi] value [esi] modify exact nomemory []
struct note_voice *current_voice(struct note_voice *);
#pragma aux current_voice = parm nomemory [edi] value [edi] modify exact []
int remaining_waves(int);
#pragma aux remaining_waves = parm nomemory [ecx] value [ecx] modify exact nomemory [edi]
int layer_count(int);
#pragma aux layer_count = parm nomemory [eax] value [eax] modify exact []

void lot7p_silence_patch_notes(struct patch *patch)
{
    int layer, left;
    unsigned i;
    struct note_voice *next;
    struct wave_struct *wave;
    struct {
        int stop_layers;
        int wait_layers;
        struct wave_struct *wave;
        struct note_voice *voice;
        int wait_left;
    } scan;

    ENTER();
    for (scan.voice = first_voice(lot7p_note_voices), i = 0;
         i < lot7p_voice_count; ++i, scan.voice = advance_voice(scan.voice + 1)) {
        if (scan.voice->flags & ACTIVE) {
            scan.stop_layers = layer_count(patch->nlayers);
            for (layer = 0; layer < scan.stop_layers; ++layer) {
                left = patch->waves[layer];
                scan.wave = patch->layer[layer];
                while (left && scan.wave != current_voice(scan.voice)->wave) {
                    scan.wave++;
                    left = remaining_waves(left) - 1;
                }
                if (waves_left(left))
                    break;
            }
            if (layer != scan.stop_layers)
                lot7p_stop_note_voice(i);
        }
    }

    /* A stop can change the active flags. Scan all current voices again
       before waiting for any that still belong to this patch. */
    for (i = 0, next = lot7p_note_voices; i < lot7p_voice_count; ++i, ++next) {
        if (next->flags & ACTIVE) {
            scan.wait_layers = layer_count(patch->nlayers);
            for (layer = 0; layer < scan.wait_layers; ++layer) {
                scan.wait_left = patch->waves[layer];
                wave = patch->layer[layer];
                while (scan.wait_left && wave != next->wave) {
                    wave = current_wave(wave) + 1;
                    scan.wait_left--;
                }
                if (scan.wait_left)
                    break;
            }
            if (layer != scan.wait_layers)
                lot7p_wait_note_voice(i);
        }
    }
    LEAVE();
}

void lot7p_silence_patch_notes_end(void) {}

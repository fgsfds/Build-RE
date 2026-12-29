/* Adapted from Deer-RE GF1NOTE. See LICENSES/README.md. */
#include "voiceirq.h"
#include "gf1note.h"

#define ENTER() do { lot7p_irq_off(); lot7p_increment_voice_critical_depth(); } while (0)
#define LEAVE() do { lot7p_leave_voice_critical(); lot7p_irq_restore(); } while (0)

short lot7p_note_active(int voice)
{
    int i;

    ENTER();
    for (i = 0; i < LAYERS; ++i) {
        /* The driver follows each entry as the next row, even after -1.
         * Compute the flat address to preserve that behavior. */
        voice = *(short *)((unsigned long)lot7p_layer_voices
                           + (unsigned)voice * sizeof(lot7p_layer_voices[0])
                           + (unsigned)i * sizeof(short));
        if (voice != -1 && lot7p_note_voice_active(i))
            break;
    }
    LEAVE();
    return i != LAYERS;
}

/* Supply the alignment before the next procedure. */
void lot7p_note_active_end(void) {}

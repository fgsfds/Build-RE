/* Adapted from Deer-RE GF1INIT. See LICENSES/README.md. */
#include "gf1irq.h"
#include "gf1drv.h"
#include "gf1card.h"

/* Restore the previous vectors after the last voice has stopped. */
extern void lot7p_music_operation_34000(int, int);

int lot7p_unload_voice_driver(void)
{
    if (!(lot7p_voice_pending_flags & 1))
        return 5;
    if (--lot7p_voice_users)
        return 0;
    lot7p_irq_off();
    lot7p_ramp_down_voices();
    lot7p_clear_voice_interrupts();
    lot7p_music_operation_34000(lot7p_gf1_irq, lot7p_midi_irq);
    lot7p_irq_restore();
    lot7p_voice_pending_flags &= ~1;
    return 0;
}

void lot7p_unload_voice_driver_end(void) {}

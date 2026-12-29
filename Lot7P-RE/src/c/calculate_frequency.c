/* Adapted from Deer-RE GF1NOTE. See LICENSES/README.md. */
#include "voiceirq.h"

#define ENTER() do { lot7p_irq_off(); lot7p_increment_voice_critical_depth(); } while (0)
#define LEAVE() do { lot7p_leave_voice_critical(); lot7p_irq_restore(); } while (0)

/* The driver supplies a nonzero playback rate and root frequency. */
unsigned long lot7p_calculate_frequency(unsigned long rate, long root, unsigned long frequency)
{
    ENTER();
    frequency = ((frequency << 9) + (root >> 1)) / root;
    frequency = ((frequency << 9) + (rate >> 1)) / rate;
    LEAVE();
    return frequency;
}

/* Supply the alignment before the next procedure. */
void lot7p_calculate_frequency_end(void) {}

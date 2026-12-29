/* Adapted from Deer-RE GF1INIT. See LICENSES/README.md. */
#include "gf1os.h"
#include "gf1drv.h"
#include "gf1card.h"

extern int lot7p_rebase_voice_ports(int);
extern void lot7p_reset_voice_critical_state(void);
extern void lot7p_initialize_voice_callbacks(void);

/* Preserve the caller's requested voice count in EDI through vector setup. */
extern int voice_limit(int);
#pragma aux voice_limit = parm [edi] value [edi] modify exact []

int lot7p_initialize_voice_card(int base, unsigned char irq, unsigned char midi,
                                unsigned char output, unsigned input, int voices)
{
    int error;
    int play = voice_limit(voices);

    lot7p_irq_off();
    error = lot7p_rebase_voice_ports(base);
    if (error) {
        lot7p_irq_restore();
        return error;
    }
    lot7p_reset_voice_critical_state();
    lot7p_initialize_voice_callbacks();
    if (!lot7p_irq_latch[irq]) {
        lot7p_irq_restore();
        return 2;
    }
    lot7p_gf1_irq = irq;
    if (!lot7p_irq_latch[midi]) {
        lot7p_irq_restore();
        return 2;
    }
    lot7p_midi_irq = midi;
    lot7p_voice_selector_first = output;
    lot7p_voice_selector_second = input;
    lot7p_install_voice_vectors(lot7p_gf1_irq, lot7p_midi_irq);
    lot7p_reset_voice_card(play);
    lot7p_irq_restore();
    return 0;
}

void lot7p_initialize_voice_card_end(void) {}

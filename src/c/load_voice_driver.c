/* Adapted from Deer-RE GF1INIT. See LICENSES/README.md. */
#include "voiceio.h"
#include "gf1os.h"
#include "gf1drv.h"
#include "gf1cfg.h"

extern int lot7p_gf1_detect_card(unsigned short);
extern int lot7p_voice_asm_init(void);

/* Keep the incremented reference count in EBX on the fast path. */
extern unsigned driver_count(unsigned);
#pragma aux driver_count = parm [ebx] value [ebx] modify exact []

int lot7p_load_voice_driver(struct gf1_config *config)
{
    int error;

    if (lot7p_voice_users) {
        lot7p_voice_users = driver_count(lot7p_voice_users + 1);
        return 0;
    }
    lot7p_voice_pending_flags = 0;
    lot7p_irq_off();
    if (!lot7p_gf1_detect_card(config->base)) {
        lot7p_irq_restore();
        return 10;
    }
    lot7p_mixer_mask = 3;
    lot7p_write_port_byte(config->base, lot7p_mixer_mask);
    error = lot7p_initialize_voice_card(config->base, config->forced_gf1_irq, config->midi_irq,
                                         config->dma1, config->dma2, config->voices);
    if (error) {
        lot7p_irq_restore();
        return error;
    }
    lot7p_set_voice_interface();
    lot7p_voice_pending_flags |= 1;
    lot7p_voice_users++;
    lot7p_irq_restore();
    error = lot7p_voice_asm_init();
    if (error)
        return error;
    lot7p_mixer_mask &= ~2;
    lot7p_write_port_byte(config->base, lot7p_mixer_mask);
    return 0;
}

void lot7p_load_voice_driver_end(void) {}

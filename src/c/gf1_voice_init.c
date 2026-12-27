/* Adapted from Deer-RE's GF1VOICE. See LICENSES/README.md. */
#include "gfslots.h"

extern volatile unsigned short lot7p_voice_count;
extern unsigned char lot7p_voice_init_data;

int lot7p_gf1_voice_init(void)
{
    unsigned short voice;

    lot7p_voice_init_data = 1;
    lot7p_active_voices = 0;
    for (voice = 0; voice < lot7p_voice_count; voice++) {
        lot7p_voice_slots[voice].serial = 0;
        lot7p_voice_slots[voice].priority = 0;
    }
    return 0;
}

/* The following public keeps Watcom's alignment after the return. */
void lot7p_gf1_voice_init_end(void) {}

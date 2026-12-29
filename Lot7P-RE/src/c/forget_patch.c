/* Adapted from Deer-RE GF1NOTE. See LICENSES/README.md. */
#include "gf1note.h"

void lot7p_forget_patch(struct patch *patch)
{
    int i;
    /* Restrict volatile access to patch changes. Making the shared field
       volatile also changes the register schedule in the startup loop. */
    volatile struct channel *ch;

    for (i = 0, ch = lot7p_note_channels; i < NCHANNEL; ++i, ++ch)
        if (ch->patch == patch)
            ch->patch = 0;
}

/* Supply the alignment before the next procedure. */
void lot7p_forget_patch_end(void) {}

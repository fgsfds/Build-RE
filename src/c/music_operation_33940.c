#include "gf1note.h"

/* The driver accepts indices 0 through 31. Keep the nine-word stride. */
unsigned note_eight_eax(unsigned);
#pragma aux note_eight_eax = parm [eax] value [eax] modify exact []

void lot7p_music_operation_33940(struct patch *value, unsigned index)
{
    unsigned eight = note_eight_eax(index * 8u);
    unsigned nine = eight + index;
    ((volatile struct channel *)((unsigned char *)&lot7p_note_channels + nine * 2u))->patch = value;
}

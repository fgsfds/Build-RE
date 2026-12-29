/* Active entries are one-based. A swapped-in slot waits for the next pass. */
#include "bsprite.h"
#include "objseq.h"

extern short active_sequence_count, active_sequence_sprites[];
extern void sequence_remove_sprite(short);

void advance_sequences(void)
{
    short i, slot, sequence;
    for (i = 1; i <= active_sequence_count; i++) {
        slot = active_sequence_sprites[i];
        sequence = (sprite[slot].lotag & 0xff00) >> 8;
        sprite[slot].picnum++;
        if (sprite[slot].picnum > object_sequence_definitions[sequence].end) {
            if (object_sequence_definitions[sequence].final) {
                sprite[slot].lotag &= 255;
                sprite[slot].picnum = object_sequence_definitions[sequence].final;
                sprite[slot].lotag |= (unsigned short)object_sequence_definitions[sequence].next << 8;
            } else
                sequence_remove_sprite(slot);
            active_sequence_sprites[i] = active_sequence_sprites[active_sequence_count];
            active_sequence_count--;
        }
    }
}

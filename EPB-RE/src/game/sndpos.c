#include "world.h"
#include "sndstate.h"

extern int play_xyz(short sound, short owner, long x, long y, long z);

/* The caller supplies a valid sprite index. The unsigned comparison
 * rejects negative sample IDs as well as IDs past the end of the bank. */
int play_sprite_sound(unsigned short sound, short owner)
{
    if (sound >= NUM_SOUNDS)
        return -1;
    /* In range, the engine can sign-extend the low word unchanged. */
    return play_xyz((short)sound, owner, sprite[owner].x, sprite[owner].y, sprite[owner].z);
}

#include "sndstate.h"

extern int FX_StopSound(int);
extern void release_sound(int);

/* Keep the packed-record byte offset in EAX and the live count in EBX.
 * These constraints do not emit instructions. */
extern unsigned state_offset(unsigned);
#pragma aux state_offset = parm [eax] value [eax] modify exact [];
extern int active_ebx(int);
#pragma aux active_ebx = parm [ebx] value [ebx] modify exact [];

void stop_last_voice(short sound)
{
    int id = sound;
    unsigned offset = state_offset(id * sizeof(SampleState));
    int count = active_ebx(((SampleState *)((unsigned)sample_state + offset))->count);

    if (count > 0) {
        FX_StopSound(((PlayingVoice *)((unsigned char *)sample_voices +
            (count - 1u) * sizeof(PlayingVoice) + id * sizeof(sample_voices[0])))->handle);
        release_sound(id);
    }
}

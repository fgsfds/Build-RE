#include "voiceirq.h"

extern volatile unsigned lot7p_active_voices;

unsigned shifted_bit(unsigned);
#pragma aux shifted_bit = parm [eax] value [eax] modify exact []
unsigned active_mask(unsigned);
#pragma aux active_mask = parm [edx] value [edx] modify exact []
unsigned count_or_bit(unsigned);
#pragma aux count_or_bit = parm [ecx] value [ecx] modify exact []

/* The allocator hands out indices 0..31, one per bit. CL is the shift count,
   then ECX holds the bit to clear while EDX holds the active mask. */
void lot7p_release_voice(unsigned index);
#pragma aux lot7p_release_voice parm [eax] modify exact [eax]
void lot7p_release_voice(unsigned index)
{
    unsigned bit, flags;

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    bit = count_or_bit(shifted_bit(1u << count_or_bit(index)));
    flags = active_mask(lot7p_active_voices);
    lot7p_active_voices = flags & ~bit;
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
}

void lot7p_release_voice_tail(void) {}

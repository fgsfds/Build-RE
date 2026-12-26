#include "voiceirq.h"

struct voice_slot {
    unsigned serial;
    unsigned priority;
    unsigned owner;
};
typedef char voice_slot_stride[sizeof(struct voice_slot) == 12 ? 1 : -1];
extern struct voice_slot lot7p_voice_slots[32];

unsigned slot_number(unsigned);
#pragma aux slot_number = parm [edx] value [edx] modify exact []
unsigned priority_args(unsigned, unsigned);
#pragma aux priority_args = parm [ecx] [ebx] value [ecx] modify exact []
unsigned priority_delta(unsigned);
#pragma aux priority_delta = parm [ebx] value [ebx] modify exact []

/* Allocation compares priority first and uses the serial number to break ties. */
void lot7p_add_voice_priority(unsigned index, unsigned delta);
#pragma aux lot7p_add_voice_priority parm [eax] [edx] modify exact [eax edx]
void lot7p_add_voice_priority(unsigned index, unsigned delta)
{
    index = priority_args(index, delta);
    delta = priority_delta(delta);
    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    lot7p_voice_slots[slot_number(index)].priority += delta;
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
}

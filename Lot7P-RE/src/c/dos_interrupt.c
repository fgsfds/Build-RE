#include "dosregs.h"

extern void lot7p_save_segment_registers(struct lot7p_segments *);
#pragma aux lot7p_save_segment_registers modify exact [eax]
extern int lot7p_dos_interrupt_segments(int, union registers *, union registers *, struct lot7p_segments *);
#pragma aux lot7p_dos_interrupt_segments modify exact [eax ebx ecx edx]

int lot7p_dos_interrupt(int vector, union registers *input, union registers *output)
{
    struct lot7p_segments segments;
    lot7p_save_segment_registers(&segments);
    return lot7p_dos_interrupt_segments(vector, input, output, &segments);
}

#include "dosregs.h"

/* The dispatcher uses EDI for input and EDX for output. */
extern void lot7p_execute_interrupt(int, union registers *, union registers *, struct lot7p_segments *);
#pragma aux lot7p_execute_interrupt parm [esi] [edi] [edx] [ebx] modify exact [eax ebx ecx edx esi edi]

int lot7p_dos_interrupt_segments(int vector, union registers *input, union registers *output,
                                 struct lot7p_segments *segments)
{
    lot7p_execute_interrupt(vector, input, output, segments);
    return output->x.eax;
}

#include "dpmireg.h"

/* The dispatcher uses EDI for input and EDX for output. */
extern void __int386x(int, union registers *, union registers *, struct segments *);
#pragma aux __int386x parm [esi] [edi] [edx] [ebx] modify exact [eax ebx ecx edx esi edi];

int int386x(int vector, union registers *input, union registers *output,
            struct segments *segments)
{
    __int386x(vector, input, output, segments);
    return output->x.eax;
}

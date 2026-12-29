#include "dpmireg.h"

extern void segread(struct segments *);
#pragma aux segread modify exact [eax];
extern int int386x(int, union registers *, union registers *, struct segments *);
#pragma aux int386x modify exact [eax ebx ecx edx];

int int386(int vector, union registers *input, union registers *output)
{
    struct segments segments;
    segread(&segments);
    return int386x(vector, input, output, &segments);
}

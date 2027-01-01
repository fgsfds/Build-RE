#include "dpmiregs.h"

/* The streams trial builds the two routines together. The original
 * DOS library keeps INTX386 and INT386 in separate members. */
#ifndef FATE_INT386_ONLY
/* The assembly dispatcher uses EDX for output and EDI for input. */
extern void dispatch_interrupt_registers(DpmiRegisters *, DpmiRegisters *, int, DpmiSegments *);
#ifdef FATE_INT386X_ONLY
#pragma aux dispatch_interrupt_registers "__int386x_" parm [edx] [edi] [esi] [ebx] modify exact [eax ebx ecx edx esi edi];
#else
#pragma aux dispatch_interrupt_registers parm [edx] [edi] [esi] [ebx] modify exact [eax ebx ecx edx esi edi];
#endif

int int386x(int vector, DpmiRegisters *input, DpmiRegisters *output, DpmiSegments *segments)
{
    dispatch_interrupt_registers(output, input, vector, segments);
    return output->eax.value;
}
#endif

#ifndef FATE_INT386X_ONLY
int int386(int, DpmiRegisters *, DpmiRegisters *);
#pragma aux int386 modify exact [eax ebx edx];
extern void vector_in_ecx(int);
#pragma aux vector_in_ecx = parm [ecx] modify exact [];
extern int saved_vector(void);
#pragma aux saved_vector = value [ecx] modify exact [];
int int386(int vector, DpmiRegisters *input, DpmiRegisters *output)
{
    DpmiSegments segments;
    vector_in_ecx(vector);
    segread(&segments);
    return int386x(saved_vector(), input, output, &segments);
}
#endif

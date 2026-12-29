#include "MCRUN.H"

/* _dos_setvect takes the vector in EAX and the address in CX:EBX. */
void _dos_setvect(unsigned, void (*)(void), unsigned);
#pragma aux _dos_setvect parm [eax] [ebx] [ecx] modify exact [eax ebx ecx]
void mc_set_vector(unsigned, void (*)(void), unsigned);
#pragma aux mc_set_vector parm [eax] [ebx] [ecx] modify exact [eax ebx ecx]

void mc_set_vector(unsigned vector, void (*handler)(void), unsigned selector)
{
    _dos_setvect(vector, handler, selector);
    mc_reset_far_null();
}

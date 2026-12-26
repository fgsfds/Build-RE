#include "dpmireg.h"

extern int _dosretax(unsigned, int);
#pragma aux _dosretax modify exact [eax edx];

/* Save the output pointer before the interrupt takes all six registers.
 * Capture EDI through EBP and expand carry into the cflag word. */
extern unsigned dos_interrupt(union registers *, union registers *);
#pragma aux dos_interrupt = "push ebp" "push edx" "mov eax,[edi]" "mov ebx,[edi+4]" \
    "mov ecx,[edi+8]" "mov edx,[edi+12]" "mov esi,[edi+16]" "mov edi,[edi+20]" "clc" \
    "int 21h" "mov ebp,edi" "pop edi" "mov [edi],eax" "mov [edi+4],ebx" \
    "mov [edi+8],ecx" "mov [edi+12],edx" "mov [edi+16],esi" "mov [edi+20],ebp" \
    "sbb eax,eax" "pop ebp" \
    parm [edi] [edx] value [eax] modify exact [eax ebx ecx edx esi edi];

int intdos(union registers *input, union registers *output)
{
    unsigned status = dos_interrupt(input, output);
    output->x.cflag = status;
    _dosretax(output->x.eax, status);
    return output->x.eax;
}

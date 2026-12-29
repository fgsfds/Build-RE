#ifndef LOT7P_VECTORS_H
#define LOT7P_VECTORS_H

#include "dosregs.h"

/* Save the INT 21h and DPMI vector pairs in distinct dword slots.
   DPMI functions 0200h and 0201h pass the real mode vector in CX:DX. */
extern int lot7p_serial_irq;
extern unsigned lot7p_dos_segment, lot7p_dos_offset;
extern unsigned lot7p_dpmi_segment, lot7p_dpmi_offset;
extern int lot7p_dos_interrupt(int, union registers *, union registers *);
#pragma aux lot7p_dos_interrupt modify exact [eax edx ebx]
extern int lot7p_dos_interrupt_segments(int, union registers *, union registers *, struct lot7p_segments *);
#pragma aux lot7p_dos_interrupt_segments modify exact [eax edx ebx ecx]

#endif

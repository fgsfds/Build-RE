#ifndef LOT7P_DPMIREG_H
#define LOT7P_DPMIREG_H

/* DPMI 0501h takes and returns a byte count or address in BX:CX.
   Carry set selects zero. The SI:DI handle is discarded in this runtime. */
extern unsigned allocate_dpmi(unsigned, unsigned);
#pragma aux allocate_dpmi = "mov ah,5" "mov al,1" "int 31h" "sbb eax,eax" "not eax" "jne short done" "mov ax,bx" "shl eax,16" "mov ax,cx" "done:" parm [bx] [cx] value [eax] modify exact [eax ebx ecx esi edi]

#endif

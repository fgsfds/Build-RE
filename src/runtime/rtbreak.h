#ifndef RUNTIME_BREAK_H
#define RUNTIME_BREAK_H

extern unsigned char _Extender, _ExtenderSubtype;
extern unsigned _curbrk;
extern unsigned __brk(unsigned);

#define SEPARATE_HEAP (((int)_Extender == 1 && !_ExtenderSubtype) || (int)_Extender == 9)
#define READ_DS_LIMIT ((int)_Extender >= 2 && (int)_Extender <= 8)

/* Watcom DOS extender services. LSL gives an inclusive limit. DPMI
 * 0501h takes the byte count in BX:CX and returns the linear address
 * in the same pair. Keep the SI:DI allocation handle at that address. */
extern unsigned data_limit(void);
#pragma aux data_limit = "xor eax,eax" "mov ax,ds" "lsl eax,eax" \
    value [eax] modify exact [eax];
extern unsigned allocate_dos(unsigned, unsigned);
#pragma aux allocate_dos = "int 21h" "sbb ebx,ebx" "not ebx" "and eax,ebx" parm [eax] [ebx] \
    value [eax] modify exact [eax ebx];
extern unsigned allocate_dpmi(unsigned, unsigned);
#pragma aux allocate_dpmi = "mov ah,5" "mov al,1" "int 31h" "sbb eax,eax" "inc eax" \
    "je short done" "mov ax,bx" "shl eax,16" "mov ax,cx" "mov [eax],di" "mov [eax+2],si" \
    "done:" parm [ebx] [ecx] value [eax] modify exact [eax ebx ecx esi edi];

#endif

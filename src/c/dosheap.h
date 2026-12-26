#ifndef LOT7P_DOSHEAP_H
#define LOT7P_DOSHEAP_H

extern unsigned char lot7p_dos_extender_kind;
extern unsigned long lot7p_program_break;
extern unsigned lot7p_adjust_program_break(unsigned);
#pragma aux lot7p_adjust_program_break modify exact [eax fs gs]

#define SEPARATE_HEAP (lot7p_dos_extender_kind == 1 || lot7p_dos_extender_kind == 9)

/* The second separate-heap interface takes the service number in EAX
   and a byte count in EBX. Convert a carry failure to address zero. */
extern unsigned allocate_dos(unsigned, unsigned);
#pragma aux allocate_dos = "int 21h" "sbb ebx,ebx" "not ebx" "and eax,ebx" parm [ebx] [eax] value [eax] modify exact [eax ebx]

#endif

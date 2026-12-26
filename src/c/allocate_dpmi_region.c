#include "dpmireg.h"

extern unsigned lot7p_dos_limit;

extern int dos_alloc(unsigned);
#pragma aux dos_alloc = "mov ah,48h" "int 21h" "rcl eax,1" "ror eax,1" parm [ebx] value [eax] modify exact [eax]
/* 8E C0 selects ES from AX. The final 66 8B C2 below copies DX to AX
   after the segment-base query, retaining the original direction bit. */
extern int dos_free(unsigned);
#pragma aux dos_free = "push es" 0x8e 0xc0 "mov ah,49h" "int 21h" "rcl eax,1" "ror eax,1" "pop es" parm [eax] value [eax] modify exact [eax]
extern unsigned segment_address(unsigned);
#pragma aux segment_address = "mov ah,0" "mov al,6" "int 31h" "mov ax,cx" "shl eax,16" 0x66 0x8b 0xc2 parm [ebx] value [eax] modify exact [eax ebx ecx edx]

/* Keep the returned selector in EBX and its duplicate in EDX while
   releasing the reservation. This register contract emits no code. */
extern int hold_segment(int, int);
#pragma aux hold_segment = parm [edx] [ebx] value [ebx] modify exact []

unsigned lot7p_allocate_dpmi_region(unsigned bytes)
{
    unsigned result;
    int reserve, segment;

    result = allocate_dpmi(bytes >> 16, bytes);
    if (result)
        return result;
    /* Preserve low DOS memory by reserving it across the smaller
       allocation. Requests above 64 KiB cannot use this fallback. */
    if (lot7p_dos_limit & 0xfff00000U)
        lot7p_dos_limit = 0xfffff;
    if (bytes <= 0x10000) {
        reserve = dos_alloc((lot7p_dos_limit >> 4) | 1);
        if (reserve >= 0) {
            segment = dos_alloc(bytes >> 4);
            segment = hold_segment(segment, segment);
            dos_free(reserve);
            if (segment >= 0)
                return segment_address(segment);
        }
    }
    return 0;
}

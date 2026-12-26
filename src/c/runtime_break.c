#include "dosheap.h"
#include "dpmireg.h"

extern unsigned lot7p_stack_top;
extern int *lot7p_errno_address(void);

enum { ENOMEM = 5, EINVAL = 9 };

unsigned lot7p_allocate_runtime_region(int increment)
{
    unsigned result;

    if (SEPARATE_HEAP) {
        if (increment > 0) {
            increment = (int)(increment + 4095U) & ~4095;
            if (lot7p_dos_extender_kind == 1)
                result = allocate_dpmi(increment >> 16, increment);
            else
                result = allocate_dos(increment, 0x80004800U);
            if (result)
                return result;
            *lot7p_errno_address() = ENOMEM;
        } else {
            *lot7p_errno_address() = EINVAL;
        }
        return ~0U;
    }
    return lot7p_adjust_program_break(lot7p_program_break + increment);
}

/* The selector query returns its sign in bit 31. The 0B F8 encoding
   is OR EDI,EAX. Read DS with 8C D8 so no operand-size prefix is added. */
extern int query_selector(unsigned);
#pragma aux query_selector = "mov ah,0edh" "int 21h" "shl eax,31" "and edi,0ffffh" 0x0b 0xf8 parm [ebx] value [edi] modify exact [eax ebx ecx edx esi edi]
extern unsigned short data_selector(void);
#pragma aux data_selector = 0x8c 0xd8 value [ax] modify exact [ax]
extern int change_limit(unsigned short, unsigned);
#pragma aux change_limit = "mov ah,4ah" "int 21h" "rcl eax,1" "ror eax,1" parm [es] [ebx] value [eax] modify exact [eax ebx ecx edx esi edi es]

unsigned lot7p_adjust_program_break(unsigned next)
{
    unsigned size, old;
    int selector;

    if (next < lot7p_stack_top) {
        *lot7p_errno_address() = ENOMEM;
        return ~0U;
    }

    /* Plain DOS resizes in paragraphs. The extenders take pages. */
    if (!lot7p_dos_extender_kind) {
        size = (next + 15) >> 4;
        if (!size)
            size = 0xfffffff;
        selector = query_selector(data_selector());
        if (selector < 0 && change_limit(selector, size) < 0) {
            *lot7p_errno_address() = ENOMEM;
            return ~0U;
        }
        if (change_limit(data_selector(), size) < 0) {
            *lot7p_errno_address() = ENOMEM;
            return ~0U;
        }
    } else {
        unsigned pages = (next + 4095) >> 12;
        if (!pages)
            pages = 0xfffff;
        if (change_limit(data_selector(), pages) < 0) {
            *lot7p_errno_address() = ENOMEM;
            return ~0U;
        }
    }
    old = lot7p_program_break;
    lot7p_program_break = next;
    return old;
}

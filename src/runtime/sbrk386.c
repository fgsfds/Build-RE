/* Adapted from Fate-RE 58b153fb, src/runtime/adjust_break.c, via Deer-RE for EPB's
 * extender values, page rounding and small-model calling convention. */
#include "rtbreak.h"

extern unsigned _STACKTOP;
extern int *__get_errno_ptr(void);

enum { ENOMEM = 5, EINVAL = 9 };

unsigned sbrk(int increment)
{
    unsigned result;

    if (SEPARATE_HEAP) {
        if (increment > 0) {
            increment = (int)(increment + 4095U) & ~4095;
            if ((int)_Extender == 1)
                result = allocate_dpmi(increment >> 16, increment);
            else
                result = allocate_dos(0x80004800U, increment);
            if (result)
                return result;
            *__get_errno_ptr() = ENOMEM;
        } else {
            *__get_errno_ptr() = EINVAL;
        }
        return ~0U;
    }
    if (READ_DS_LIMIT)
        _curbrk = data_limit() + 1;
    return __brk(_curbrk + increment);
}

extern int query_selector(unsigned);
#pragma aux query_selector = "mov ah,0edh" "int 21h" "shl eax,31" "and edi,0ffffh" \
    "or edi,eax" parm [ebx] value [edi] modify exact [eax ebx ecx edx esi edi];
extern unsigned short data_selector(void);
#pragma aux data_selector = "mov ax,ds" value [ax] modify exact [ax];
extern int change_limit(unsigned short, unsigned);
#pragma aux change_limit = "mov ah,4ah" "int 21h" "rcl eax,1" "ror eax,1" parm [es] [ebx] \
    value [eax] modify exact [eax ebx ecx edx esi edi es];

unsigned __brk(unsigned next)
{
    unsigned size, old;
    int selector;

    if (next < _STACKTOP) {
        *__get_errno_ptr() = ENOMEM;
        return ~0U;
    }

    /* Plain DOS resizes in paragraphs. Other extenders take pages,
     * except the Rational subtype that expects a paragraph count. */
    if (!_Extender) {
        size = (next + 15) >> 4;
        if (!size)
            size = 0xfffffff;
        selector = query_selector(data_selector());
        if (selector < 0 && change_limit(selector, size) < 0) {
            *__get_errno_ptr() = ENOMEM;
            return ~0U;
        }
        if (change_limit(data_selector(), size) < 0) {
            *__get_errno_ptr() = ENOMEM;
            return ~0U;
        }
    } else {
        size = (next + 4095) >> 12;
        if (!size)
            size = 0xfffff;
        if ((int)_Extender == 1 && (int)_ExtenderSubtype == 1)
            size <<= 8;
        if (change_limit(data_selector(), size) < 0) {
            *__get_errno_ptr() = ENOMEM;
            return ~0U;
        }
    }
    old = _curbrk;
    _curbrk = next;
    return old;
}

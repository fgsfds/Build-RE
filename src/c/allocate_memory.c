#include "heapreg.h"

void *lot7p_allocate_block(unsigned, unsigned, struct region *);
#pragma aux lot7p_allocate_block "__MemAllocator" modify exact [eax ebx edx]

/* Watcom 9.01 rejects MOV EDX,DS by name. 8C DA reads DS into DX.
   Reserve EBX for the region address after the selector read. */
unsigned short heap_segment(void *);
#pragma aux heap_segment = 0x8c 0xda parm [eax] value [dx] modify exact [ebx edx]

int lot7p_grow_heap(unsigned);
#pragma aux lot7p_grow_heap modify exact [eax es fs gs]
int lot7p_need_memory(unsigned);
#pragma aux lot7p_need_memory modify exact [eax]
void *lot7p_allocate_memory(unsigned);
#pragma aux lot7p_allocate_memory modify exact [eax]

void *lot7p_allocate_memory(unsigned size)
{
    void *p;
    unsigned char expanded;
    if (!size)
        return 0;
    /* Grow once before consulting the out-of-memory hook. */
    do {
        expanded = 0;
        do {
            p = lot7p_allocate_block(size, heap_segment(&lot7p_heap_anchor), &lot7p_heap);
            if (p)
                goto done;
            if (expanded || !lot7p_grow_heap(size)) {
                if (!lot7p_need_memory(size))
                    goto done;
                break;
            }
            expanded = 1;
        } while (1);
    } while (1);
done:
    lot7p_heap_clean = 0;
    return p;
}

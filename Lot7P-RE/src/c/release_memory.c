#include "heapreg.h"

void lot7p_release_block(void *, unsigned, struct region *);
#pragma aux lot7p_release_block "__MemFree" modify exact [eax ebx edx]

/* Watcom 9.01 rejects MOV EDX,DS by name. 8C DA reads DS into DX.
   Keep the block pointer in EBX across the selector read. */
unsigned short heap_segment(void *);
#pragma aux heap_segment = 0x8c 0xda parm [eax] value [dx] modify exact [edx]

void lot7p_release_memory(void *p)
{
    lot7p_release_block(p, heap_segment(&lot7p_heap_anchor), &lot7p_heap);
    lot7p_heap_clean = 0;
}

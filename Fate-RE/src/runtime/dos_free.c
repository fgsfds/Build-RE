#ifdef FATE_CRT_MEMBER
#pragma aux near_heap_head "___nheapbeg";
#pragma aux largest_prior_free_block "___LargestSizeB4MiniHeapRover";
#pragma aux near_heap_rover "___MiniHeapRover";
#pragma aux near_heap_clean "___nheap_clean";
#endif

/* Return near-heap allocations to the heap that owns them. */
#include "heapreg.h"

extern unsigned block_in_ebx(unsigned);
#pragma aux block_in_ebx = parm [ebx] value [ebx] modify exact [];

extern unsigned selector_edx(unsigned);
#pragma aux selector_edx = parm [edx] value [edx] modify exact [eax];
extern unsigned value_in_eax(unsigned);
#pragma aux value_in_eax = parm [eax] value [eax] modify exact [];
extern HeapRegion *next_in_edx(HeapRegion *);
#pragma aux next_in_edx = parm [edx] value [edx] modify exact [];
/* Keep the release registers and the caller's index registers live
 * through the size read. Watcom then holds the cached maximum in EBP
 * and preserves EBP at the function boundary. */
extern unsigned release_eax(void), release_ebx(void);
extern unsigned caller_esi(void), caller_edi(void);
#pragma aux release_eax = "" value [eax] modify exact [];
#pragma aux release_ebx = "" value [ebx] modify exact [];
#pragma aux caller_esi = "" value [esi] modify exact [];
#pragma aux caller_edi = "" value [edi] modify exact [];
extern unsigned size_in_edx(unsigned, unsigned, unsigned, unsigned, unsigned);
#pragma aux size_in_edx = "" parm [edx] [eax] [ebx] [esi] [edi] value [edx] modify exact [];
extern HeapRegion *heap_in_ecx(HeapRegion *);
#pragma aux heap_in_ecx = parm [ecx] value [ecx] modify exact [];
extern unsigned char high_byte_in_ax(unsigned char);
#pragma aux high_byte_in_ax = parm [ah] value [ah] modify exact [eax];
extern void release_heap_block(unsigned block, HeapRegion *heap,
                               unsigned selector);
#pragma aux release_heap_block "__MemFree" parm [eax] [ebx] [edx] modify exact [eax edx];

void free(void *allocation);
#ifdef FATE_CRT_MEMBER
#pragma aux free "_nfree_" parm [eax] modify exact [eax];
#else
#pragma aux free parm [eax] modify exact [eax];
#endif

void free(void *allocation)
{
    unsigned block;
    HeapRegion *heap;
    HeapRegion *next;
    unsigned short selector;
    unsigned segment;
    unsigned heap_largest;

    block = block_in_ebx((unsigned)allocation);
    heap = heap_in_ecx(near_heap_head);
    /* Even a null block is passed to __MemFree in this runtime. The
       last region catches any block outside the bounded intervals. */
    for (; (next = next_in_edx(heap->next)) != 0; heap = heap->next) {
        if ((unsigned)heap <= block && block < (unsigned)next)
            break;
    }

    selector = (__segment)heap;
    hold_heap_head(&near_heap_head);
    segment = selector_edx(selector);
    block = value_in_eax(block);
    release_heap_block(block, heap, segment);
    if (heap != near_heap_rover) {
        unsigned largest = largest_prior_free_block;
        heap_largest = size_in_edx(heap->largest_free, release_eax(), release_ebx(),
                                   caller_esi(), caller_edi());
        if (heap_largest > largest)
            largest_prior_free_block = heap_largest;
    }
    near_heap_clean = high_byte_in_ax(0);
}

#ifdef FATE_CRT_MEMBER
#pragma aux release_block "free_";
void release_block(void *allocation)
{
    free(allocation);
}
#endif

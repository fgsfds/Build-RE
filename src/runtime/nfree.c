/* Adapted from Fate-RE for Deer's CLIB3R. See README.md. */
#include "rtregion.h"

HeapRegion *__MiniHeapFreeRover;

extern void release_heap_block(void *, HeapRegion *, unsigned);
#pragma aux release_heap_block "__MemFree" parm [eax] [ebx] [edx];

void _nfree(void *allocation);
#pragma aux _nfree parm [eax];
void _nfree(void *allocation)
{
    HeapRegion *heap;
    unsigned short selector;

    if (!allocation)
        return;

    /* The last region has no upper bound in the linked list. */
    heap = __MiniHeapFreeRover;
    if (!heap || (unsigned)heap > (unsigned)allocation ||
        (unsigned)allocation >= (unsigned)heap->next) {
        for (heap = __nheapbeg; heap->next; heap = heap->next) {
            if ((unsigned)heap <= (unsigned)allocation &&
                (unsigned)allocation < (unsigned)heap->next)
                break;
        }
    }

    selector = (__segment)heap;
    hold_heap_head(&__nheapbeg);
    release_heap_block(allocation, heap, selector);
    __MiniHeapFreeRover = heap;
    if ((unsigned)heap < (unsigned)__MiniHeapRover &&
        heap->largest_free > __LargestSizeB4MiniHeapRover)
        __LargestSizeB4MiniHeapRover = heap->largest_free;
    __nheap_clean = 0;
}

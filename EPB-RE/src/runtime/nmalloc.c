/* Watcom 10.5 CLIB3R. Adapted from Deer-RE and Fate-RE. */
#include "rtregion.h"

HeapRegion *__nheapbeg = 0;
HeapRegion *__MiniHeapRover = 0;
unsigned __LargestSizeB4MiniHeapRover = 0;

/* Empty register constraints shape the Watcom live ranges without emitting code. */
extern unsigned rounding_input(unsigned, unsigned char);
#pragma aux rounding_input = parm [edi] [ah] value [edi] modify exact [];
extern unsigned request_in_di(unsigned);
#pragma aux request_in_di = parm [edi] value [edi] modify exact [];

/* The allocation call uses Watcom's segment-saving convention. */
extern void *allocate_region(unsigned, unsigned, HeapRegion *);
#pragma aux allocate_region "__MemAllocator" parm [edx] [eax] [ebx] value [eax] modify [es fs gs];
extern unsigned grow_region(unsigned);
#pragma aux grow_region "__ExpandDGROUP_" parm [eax] value [eax];
extern unsigned request_region(unsigned);
#pragma aux request_region "__nmemneed_" parm [eax] value [eax];

void *_nmalloc(unsigned size);
#pragma aux _nmalloc parm [eax] value [eax];
/* Watcom folds these public entry points onto the same CODE offset. */
void *malloc(unsigned size)
{
    return _nmalloc(size);
}

void *_nmalloc(unsigned size)
{
    unsigned minimum, rounded;
    void *result;
    unsigned char expanded;
    HeapRegion *heap;
    HeapRegion **head;

    /* Reject a size that cannot accommodate the heap header and rounding. */
    if (!size || size > ~0U - 43U)
        return 0;
    head = &__nheapbeg;
    expanded = 0;
    result = 0;
    rounded = rounding_input(request_in_di(size + 3U), expanded) & ~3U;

    for (;;) {
        minimum = rounded;
        if (minimum < 12U)
            minimum = 12U;
        /* A smaller request may fit before the rover. Restart in that
           case and also when the rover is empty. */
        if (minimum > __LargestSizeB4MiniHeapRover) {
            heap = __MiniHeapRover;
            if (!heap) {
                __LargestSizeB4MiniHeapRover = 0;
                heap = __nheapbeg;
            }
        } else {
            __LargestSizeB4MiniHeapRover = 0;
            heap = __nheapbeg;
        }

        for (; heap; heap = heap->next) {
            unsigned short selector = (__segment)heap;
            __MiniHeapRover = heap;
            hold_heap_head(head);
            result = allocate_region(selector, size, heap);
            if (result)
                goto done;
            if (heap->largest_free > __LargestSizeB4MiniHeapRover)
                __LargestSizeB4MiniHeapRover = heap->largest_free;
        }

        /* Try growing once before asking the memory hook to retry. */
        if (expanded || !grow_region(size)) {
            if (!request_region(size))
                break;
            expanded = 0;
        } else {
            expanded = 1;
        }
    }
done:
    __nheap_clean = 0;
    return result;
}

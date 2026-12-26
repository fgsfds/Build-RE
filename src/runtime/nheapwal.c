#include "rtregion.h"

struct HeapInfo {
    void __far *entry;
    unsigned size;
    int state;
};

typedef char heap_info_size_check[sizeof(struct HeapInfo) == 14 ? 1 : -1];

enum { HEAP_OK = 0, HEAP_EMPTY = 1, HEAP_BAD_NODE = 3, HEAP_END = 4 };
enum { ENTRY_USED, ENTRY_FREE };

int __NHeapWalk(struct HeapInfo *, HeapRegion *);

int _nheapwalk(struct HeapInfo *info)
{
    return __NHeapWalk(info, __nheapbeg);
}

int __NHeapWalk(struct HeapInfo *info, HeapRegion *heap)
{
    unsigned *block, *next;

    if (!heap)
        return HEAP_EMPTY;

    block = (unsigned __near *)info->entry;
    if (!block) {
        block = (unsigned *)(heap + 1);
    } else {
        /* A resumed walk locates the region from the saved block address. */
        heap = __nheapbeg;
        while (heap->next && ((unsigned)heap > (unsigned)block ||
                              (unsigned)block >= (unsigned)heap->next))
            heap = heap->next;
        next = (unsigned *)((unsigned)block + (*block & ~1U));
        if ((unsigned)next <= (unsigned)block)
            return HEAP_BAD_NODE;
        block = next;
    }

    /* An all-ones tag ends a region. */
    while (*block == ~0U) {
        if (!heap->next) {
            info->state = 0;
            info->size = 0;
            info->entry = 0;
            return HEAP_END;
        }
        heap = heap->next;
        block = (unsigned *)(heap + 1);
    }

    info->state = ENTRY_FREE;
    info->entry = block;
    info->size = *block & ~1U;
    if (*block & 1)
        info->state = ENTRY_USED;
    return HEAP_OK;
}

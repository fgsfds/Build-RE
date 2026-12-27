/* Deer 1.06 CLIB3R near-heap expansion. See README.md. */
#include "rtregion.h"

extern unsigned char _Extender, _ExtenderSubtype, __fheap_clean;
extern int __ExpandDGROUP(unsigned);
extern void _nfree(void *);
void *_nexpand(void *, unsigned);

enum ExpandResult { DONE, FAILED, GROW };

/* Small-model register constraints, all instruction-free. The head address
 * stays in EAX for the selector read. The split tag stays in EDX
 * until the new block size is committed. */
extern __segment heap_selector(HeapRegion **, __segment);
#pragma aux heap_selector = parm nomemory [eax] [dx] value [dx] modify exact [dx];
extern void hold_split_tag(unsigned *);
#pragma aux hold_split_tag = parm nomemory [edx] modify exact nomemory [];

#define CAN_GROW_DGROUP \
    ((((int)_Extender == 1 && !_ExtenderSubtype) || (int)_Extender == 9) ? 0 : 1)

/* The only caller passes DS. This small-model member retains the selector
 * test but has no separate far-heap path. The final region has no upper
 * bound in the list. */
#define FIND_REGION(heap, selector, block) do { \
    __segment ds = (__segment)__nheapbeg; \
    ds = heap_selector(&__nheapbeg, ds); \
    if (selector == ds) { \
        for (heap = __nheapbeg; heap->next; heap = heap->next) { \
            if ((unsigned)heap <= (unsigned)block && \
                (unsigned)block < (unsigned)heap->next) \
                break; \
        } \
    } \
} while (0)

/* Watcom folds this entry into _nexpand and moves its first block
 * ahead of __HeapManager_expand. Keep the definitions in this order. */
void *_expand(void *block, unsigned size)
{
    return _nexpand(block, size);
}

int __HeapManager_expand(__segment selector, void *block, unsigned requested, unsigned *needed)
{
    unsigned size, available, count, remaining;
    unsigned *tag;
    HeapRegion *heap;
    struct HeapNode *node, *after, *before;

    size = (requested + 7U) & ~3U;
    if (size < requested)
        size = ~0U;
    if (size < sizeof(struct HeapNode))
        size = sizeof(struct HeapNode);
    tag = (unsigned *)block - 1;
    available = *tag & ~1U;

    if (size > available) {
        node = (struct HeapNode *)((char *)tag + available);
        *needed = size - available;
        for (;;) {
            count = node->size;
            if (count == ~0U)
                return GROW;
            if (count & 1)
                break;

            after = node->next;
            before = node->previous;
            FIND_REGION(heap, selector, block);
            if (heap->rover == node)
                heap->rover = heap->rover->previous;

            /* Consume whole nodes until the remainder can hold a header. */
            if (count < *needed || (remaining = count - *needed) < sizeof(struct HeapNode)) {
                before->next = after;
                after->previous = before;
                *tag += count;
                --heap->free_blocks;
                __fheap_clean = 0;
                if (count >= *needed)
                    return DONE;
                *needed -= count;
                node = (struct HeapNode *)((char *)node + count);
            } else {
                node = (struct HeapNode *)((char *)node + *needed);
                node->size = remaining;
                node->previous = before;
                node->next = after;
                before->next = node;
                after->previous = node;
                *tag += *needed;
                hold_split_tag(tag);
                __fheap_clean = 0;
                return DONE;
            }
        }
        return FAILED;
    } else {
        /* Release the tail through _nfree so it can merge adjacent blocks. */
        count = available - size;
        if (count >= sizeof(struct HeapNode)) {
            *tag = size | 1;
            tag = (unsigned *)((char *)tag + size);
            *tag = count | 1;
            FIND_REGION(heap, selector, block);
            ++heap->allocated_blocks;
            _nfree(tag + 1);
        }
    }
    return DONE;
}

void *_nexpand(void *block, unsigned size)
{
    struct { unsigned grew : 1; } flags;
    unsigned need;
    int result;

    flags.grew = 0;
    for (;;) {
        __segment ds = (__segment)__nheapbeg;
        ds = heap_selector(&__nheapbeg, ds);
        result = __HeapManager_expand(ds, block, size, &need);
        if (result == DONE)
            return block;
        if (result == FAILED)
            break;
        if (!CAN_GROW_DGROUP)
            break;
        if (result == GROW) {
            if (flags.grew || !__ExpandDGROUP(need))
                break;
            flags.grew = 1;
        }
    }
    return 0;
}

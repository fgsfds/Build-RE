#ifndef RUNTIME_REGION_H
#define RUNTIME_REGION_H

struct HeapNode {
    unsigned size;
    struct HeapNode *previous, *next;
};

/* The free list is circular, ending at the region's own list head. */
typedef struct HeapRegion HeapRegion;
struct HeapRegion {
    unsigned size;
    HeapRegion *previous, *next;
    struct HeapNode *rover;
    unsigned largest_before_rover;
    unsigned largest_free;
    unsigned allocated_blocks, free_blocks;
    struct HeapNode free_list;
};

typedef char heap_region_size_check[sizeof(HeapRegion) == 44 ? 1 : -1];

extern HeapRegion *__nheapbeg, *__MiniHeapRover;
extern unsigned __LargestSizeB4MiniHeapRover;
extern unsigned char __nheap_clean;
extern unsigned __minreal, _amblksiz;

/* Keep the head address in EAX across the selector read. No instructions. */
extern void hold_heap_head(HeapRegion **);
#pragma aux hold_heap_head = parm [eax] modify exact [];

#endif

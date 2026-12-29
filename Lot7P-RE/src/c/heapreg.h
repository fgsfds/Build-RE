#ifndef LOT7P_HEAPREG_H
#define LOT7P_HEAPREG_H

/* Only one selector and rover in this Watcom generation. The circular
   sentinel starts at +28. __MemAllocator splits at twelve bytes. */
struct region {
    unsigned reserved[2];
    void *rover;
    unsigned largest_before_rover, largest, allocated, available;
    unsigned sentinel_size;
    void *prev, *next;
};
typedef char region_size[sizeof(struct region) == 40 ? 1 : -1];

extern struct region lot7p_heap;
extern void *lot7p_heap_anchor;
extern unsigned char lot7p_heap_clean;

#endif

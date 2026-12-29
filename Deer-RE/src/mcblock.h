#ifndef MC_BLOCK_H
#define MC_BLOCK_H

typedef unsigned char uint8;
typedef unsigned short uint16;
typedef unsigned uint32;

/* MemCheck uses byte packing and includes both guards in the recorded size. */
struct mc_allocation {
    uint8 *address;
    uint16 flags;
    uint32 tag, size;
    const char *file;
    uint32 line;
};
typedef char allocation_size_check[sizeof(struct mc_allocation) == 22 ? 1 : -1];

extern uint8 mc_guard_width;
extern uint16 mc_guard_pattern[8];

#endif

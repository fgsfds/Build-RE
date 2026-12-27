// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "tileart.h"

extern void lot7p_return_six(void);
#pragma aux lot7p_return_six aborts modify exact []

void lot7p_reset_tile_cache(void)
{
    int i;

    /* Permanent tiles start at or above the reduced cache limit. The missing
       tile sentinel is unsigned and also survives this comparison. */
    for (i = 0; i < 4096; ++i)
        if (lot7p_cache_base + lot7p_cache_size > lot7p_tile_cache[i])
            lot7p_tile_cache[i] = ~0UL;

    lot7p_fifo_head = 0;
    lot7p_fifo_tail = 0;
    lot7p_cache_cursor = 0;
}

#define EVICT() do { \
    lot7p_tile_cache[lot7p_fifo_tile[lot7p_fifo_head]] = ~0UL; \
    lot7p_fifo_head = (lot7p_fifo_head + 1) & 4095; \
} while (0)
#define OLDEST lot7p_fifo_offset[lot7p_fifo_head]
#define END_OFFSET ((long)((unsigned long)lot7p_cache_cursor + lot7p_tile_length[tile]))

extern int tile_slot(int);
#pragma aux tile_slot = parm [edx] value [edx] modify exact []

void lot7p_allocate_tile(int number)
{
    short tile = number;

    /* A wrapping request displaces entries on both sides of the end.
       The queue holds relative offsets, even after the tile gets its
       absolute pixel address. */
    if (END_OFFSET > lot7p_cache_size) {
        while (OLDEST >= lot7p_cache_cursor && lot7p_fifo_head != lot7p_fifo_tail)
            EVICT();
        while (OLDEST < lot7p_tile_length[tile_slot(tile)] && lot7p_fifo_head != lot7p_fifo_tail)
            EVICT();
        lot7p_tile_cache[tile] = 0;
        lot7p_cache_cursor = lot7p_tile_length[tile];
    } else {
        while (OLDEST < END_OFFSET && OLDEST >= lot7p_cache_cursor &&
               lot7p_fifo_head != lot7p_fifo_tail)
            EVICT();
        lot7p_tile_cache[tile] = lot7p_cache_cursor;
        lot7p_cache_cursor = END_OFFSET;
    }

    lot7p_fifo_tile[lot7p_fifo_tail] = tile;
    lot7p_fifo_offset[lot7p_fifo_tail] = lot7p_tile_cache[tile];
    lot7p_fifo_tail = (lot7p_fifo_tail + 1) & 4095;
    if (lot7p_tile_cache[tile] != ~0UL)
        lot7p_tile_cache[tile] += lot7p_cache_base;
    lot7p_return_six();
}

long lot7p_permanent_tile(short tile, long width, long height)
{
    long i, size, available, index;

    if (width <= 0 || height <= 0 || ((unsigned)(index = tile) & ~4095U) != 0)
        return -1;
    size = (unsigned long)width * height;
    available = (unsigned long)lot7p_cache_size - size;
    if (available < 0x40000)
        return -1;
    lot7p_cache_size = available;
    lot7p_tile_cache[index] = lot7p_cache_base + lot7p_cache_size;
    lot7p_tile_widths[index] = width;
    lot7p_tile_heights[index] = height;
    lot7p_tile_length[index] = size;
    lot7p_tile_flags[index] = 0;

    /* Each nibble holds a base-two exponent between zero and 15. */
    i = 15;
    goto test_width;
    do {
        if (--i <= 0)
            break;
    test_width:
        ;
    } while ((1L << i) > width);
    lot7p_tile_log_size[tile] = i;
    i = 15;
    goto test_height;
    do {
        if (--i <= 0)
            break;
    test_height:
        ;
    } while ((1L << i) > height);
    lot7p_tile_log_size[tile] += i << 4;
    lot7p_reset_tile_cache();
    return lot7p_tile_cache[tile];
}

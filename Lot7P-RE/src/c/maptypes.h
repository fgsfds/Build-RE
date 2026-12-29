#ifndef LOT7P_MAPTYPES_H
#define LOT7P_MAPTYPES_H

/* The early Build map format uses 32-byte sector and wall records.
   Only members used by the restored queries are named. */
struct sector {
    short first_wall, wall_count;
    unsigned char prefix[4];
    long ceiling;
    short ceiling_tile;
    unsigned char middle[6];
    long floor;
    short floor_tile;
    unsigned char end[6];
};

struct wall {
    long x, y;
    short point2;
    unsigned char reserved[6];
    short tile;
    unsigned char padding[2];
    short adjacent;
    short opposite;
    unsigned char end[8];
};

extern struct sector lot7p_sectors[1024];
extern struct wall lot7p_walls[4096];
extern short lot7p_sector_count;

/* Both the neighbor walk and vertical clip can read the record before
   sector zero. Use a 32-bit flat address for a sector hint of -1. */
#define LOT7P_SECTOR_PTR(s) \
    ((struct sector *)((unsigned long)lot7p_sectors + (long)(s) * sizeof(struct sector)))

typedef char lot7p_map_sizes[
    sizeof(short) == 2 && sizeof(long) == 4 &&
    sizeof(struct sector) == 32 && sizeof(struct wall) == 32 ? 1 : -1];

#endif

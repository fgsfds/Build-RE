#ifndef LOT7P_MAPTYPES_H
#define LOT7P_MAPTYPES_H

/* The early Build map format uses 32-byte sector and wall records.
   Only members used by the restored queries are named. */
struct sector {
    short first_wall, wall_count;
    unsigned char prefix[4];
    long ceiling;
    unsigned char middle[8];
    long floor;
    unsigned char end[8];
};

struct wall {
    long x, y;
    short point2;
    unsigned char reserved[10];
    short adjacent;
    short opposite;
    unsigned char end[8];
};

extern struct sector lot7p_sectors[1024];
extern struct wall lot7p_walls[4096];
extern short lot7p_sector_count;

typedef char lot7p_map_sizes[
    sizeof(short) == 2 && sizeof(long) == 4 &&
    sizeof(struct sector) == 32 && sizeof(struct wall) == 32 ? 1 : -1];

#endif

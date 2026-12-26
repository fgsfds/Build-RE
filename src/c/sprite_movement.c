// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "maptypes.h"
#include "sprlist.h"
#include "tileart.h"

extern void lot7p_update_sector(long x, long y, short *sector);
#pragma aux lot7p_update_sector modify exact [eax]
extern int lot7p_change_sector(short slot, short sector);
#pragma aux lot7p_change_sector modify exact [eax edx]

int lot7p_set_sprite(short slot, long x, long y, long z)
{
    short sector;

    lot7p_sprites[slot].x = x;
    lot7p_sprites[slot].y = y;
    lot7p_sprites[slot].z = z;
    sector = lot7p_sprites[slot].sector;
    lot7p_update_sector(x, y, &sector);
    if (sector < 0)
        return -1;
    if (sector != lot7p_sprites[slot].sector)
        lot7p_change_sector(slot, sector);
    return 0;
}

extern int lot7p_clip_move(long *, long *, long *, short *, long, long,
                           long, long, long, unsigned char);
#pragma aux lot7p_clip_move modify exact [eax edx ebx ecx]

/* clip_move can leave sector -1. The original game still reads the
   record before sector zero. Use a 32-bit flat address for that lookup. */
#define SECTOR_AT(s) \
    ((struct sector *)((unsigned long)lot7p_sectors + (long)(s) * sizeof(struct sector)))

int lot7p_move_sprite(short slot, long dx, long dy, long dz, long distance,
                      long ceiling, long floor, unsigned char mode, long ticks)
{
    short current = lot7p_sprites[slot].sector;
    long z = lot7p_sprites[slot].z;
    short result;

    /* Clip at the tile center, then apply the vertical velocity to the
       original sprite position. All horizontal scaling wraps at 32 bits. */
    z -= (unsigned long)lot7p_tile_heights[lot7p_sprites[slot].tile]
         * lot7p_sprites[slot].y_repeat << 1;
    result = lot7p_clip_move(&lot7p_sprites[slot].x, &lot7p_sprites[slot].y, &z, &current,
                             (unsigned long)dx * ticks << 11,
                             (unsigned long)dy * ticks << 11,
                             distance, ceiling, floor, mode);
    if (current != lot7p_sprites[slot].sector && current >= 0)
        lot7p_change_sector(slot, current);

    z = (unsigned long)lot7p_sprites[slot].z + ((long)((unsigned long)dz * ticks) >> 3);
    if (z > SECTOR_AT(current)->ceiling && z <= SECTOR_AT(current)->floor)
        lot7p_sprites[slot].z = z;
    else if (!result)
        return 0x4000 + current;
    return result;
}

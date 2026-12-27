// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "maptypes.h"
#include "sprlist.h"
#include "artio.h"
#include "mapio.h"

/* Both exits share the register restores and ret 8 in draw_wall_columns. */
extern int lot7p_return_map(int);
#pragma aux lot7p_return_map aborts parm [eax] modify exact []

/* The file reader clears 128 dwords per array. */
extern void clear_visibility(unsigned char *, unsigned, unsigned);
#pragma aux clear_visibility = "rep stosd" parm [edi] [ecx] [eax] modify exact [edi ecx eax]

extern int release_map_frame(int);
#pragma aux release_map_frame = "add esp,16" parm [eax] value [eax] modify exact []

int lot7p_load_map_file(const char *path, long *x, long *y, long *z, short *angle, short *sector)
{
    short file, i, count;
    int result;

    file = lot7p_open_handle(path, 0x202, 0x100);
    if (file == -1) {
        lot7p_map_version = 4;
        result = -1;
        goto done;
    }
    lot7p_read_handle(file, &lot7p_map_version, 4);
    /* A bad version returns without closing the handle. */
    if (lot7p_map_version != 4) {
        result = -1;
        goto done;
    }
    lot7p_reset_sprites();
    clear_visibility(lot7p_sprite_visibility, 128, 0);
    clear_visibility(lot7p_wall_visibility, 128, 0);
    lot7p_read_handle(file, x, 4);
    lot7p_read_handle(file, y, 4);
    lot7p_read_handle(file, z, 4);
    lot7p_read_handle(file, angle, 2);
    lot7p_read_handle(file, sector, 2);
    lot7p_read_handle(file, &lot7p_sector_count, 2);
    lot7p_read_handle(file, &lot7p_wall_count, 2);
    lot7p_read_handle(file, &count, 2);

    for (i = 0; i < lot7p_sector_count; ++i)
        lot7p_read_handle(file, &lot7p_sectors[i], sizeof(struct sector));
    for (i = 0; i < lot7p_wall_count; ++i)
        lot7p_read_handle(file, &lot7p_walls[i], sizeof(struct wall));
    for (i = 0; i < count; ++i) {
        lot7p_read_handle(file, &lot7p_sprites[i], sizeof(struct sprite));
        lot7p_link_sprite(lot7p_sprites[i].sector, lot7p_sprites[i].status);
    }
    lot7p_close_handle(file);
    result = 0;
done:
    return lot7p_return_map(release_map_frame(result));
}

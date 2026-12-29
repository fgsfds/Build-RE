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

extern int lot7p_write_handle(int, const void *, unsigned);
#pragma aux lot7p_write_handle modify exact [eax edx ebx]

extern int release_map_frame(int);
#pragma aux release_map_frame = "add esp,8" parm [eax] value [eax] modify exact []

int lot7p_save_map_file(const char *path, long *x, long *y, long *z, short *angle, short *sector)
{
    short file, i, status, count;
    int result;

    file = lot7p_open_handle(path, 0x261, 0x80);
    if (file == -1) {
        result = -1;
        goto done;
    }
    lot7p_write_handle(file, &lot7p_map_version, 4);
    lot7p_write_handle(file, x, 4);
    lot7p_write_handle(file, y, 4);
    lot7p_write_handle(file, z, 4);
    lot7p_write_handle(file, angle, 2);
    lot7p_write_handle(file, sector, 2);
    lot7p_write_handle(file, &lot7p_sector_count, 2);
    lot7p_write_handle(file, &lot7p_wall_count, 2);
    /* Count and emit in status-chain order, skipping the free list. */
    count = 0;
    status = 0;
    do {
        i = lot7p_status_heads[status];
        while (i != -1) {
            ++count;
            i = lot7p_next_status[i];
        }
    } while (++status < MAX_LISTS);
    lot7p_write_handle(file, &count, 2);
    for (i = 0; i < lot7p_sector_count; ++i)
        lot7p_write_handle(file, &lot7p_sectors[i], sizeof(struct sector));
    for (i = 0; i < lot7p_wall_count; ++i)
        lot7p_write_handle(file, &lot7p_walls[i], sizeof(struct wall));
    status = 0;
    do {
        i = lot7p_status_heads[status];
        while (i != -1) {
            lot7p_write_handle(file, &lot7p_sprites[i], sizeof(struct sprite));
            i = lot7p_next_status[i];
        }
    } while (++status < MAX_LISTS);
    lot7p_close_handle(file);
    result = 0;
done:
    return lot7p_return_map(release_map_frame(result));
}

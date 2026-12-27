// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "tileart.h"
#include "artio.h"

extern long lot7p_archive_number, lot7p_art_version, lot7p_tile_count;
extern long lot7p_first_tile[260], lot7p_last_tile[260];
extern unsigned long lot7p_total_tile_bytes;

extern void lot7p_reset_tile_cache(void);
#pragma aux lot7p_reset_tile_cache modify exact [eax]
extern char *lot7p_string_copy(char *, const char *);
#pragma aux lot7p_string_copy modify exact [eax edx]
extern void *lot7p_allocate_memory(unsigned);
#pragma aux lot7p_allocate_memory modify exact [eax]

/* Drop the local archive slot and EBP. The other five registers are
   restored by the serial installer's shared exit. The tile allocator
   and animation step can also enter directly at the EBP restore. */
extern void release_art_frame(int);
#pragma aux release_art_frame = "add esp,4" "pop ebp" parm [eax] modify exact []
extern void lot7p_return_five(void);
#pragma aux lot7p_return_five aborts modify exact []

#define FIRST lot7p_first_tile[archive]
#define LAST lot7p_last_tile[archive]
#define COUNT ((unsigned long)LAST - FIRST + 1)

int lot7p_initialize_art(const char *name)
{
    short i, j, archive, handle;
    unsigned long offset;
    int result;

    i = 0;
    do {
        lot7p_tile_length[i] = 0;
    } while (++i < 4096);
    lot7p_reset_tile_cache();
    lot7p_string_copy(lot7p_archive_name, name);
    i = 0;
    do {
        lot7p_tile_widths[i] = 0;
        lot7p_tile_heights[i] = 0;
        lot7p_tile_flags[i] = 0;
    } while (++i < 4096);

    lot7p_total_tile_bytes = 0;
    lot7p_archive_number = 0;
    do {
        archive = lot7p_archive_number;
        lot7p_archive_name[7] = '0' + archive % 10;
        lot7p_archive_name[6] = '0' + (archive / 10) % 10;
        lot7p_archive_name[5] = '0' + (archive / 100) % 10;
        handle = lot7p_open_handle(lot7p_archive_name, 0x200, 0x100);
        if (handle != -1) {
            lot7p_read_handle(handle, &lot7p_art_version, 4);
            if (lot7p_art_version != 1) {
                result = -1;
                goto finish;
            }
            lot7p_read_handle(handle, &lot7p_tile_count, 4);
            lot7p_read_handle(handle, &lot7p_first_tile[archive], 4);
            lot7p_read_handle(handle, &lot7p_last_tile[archive], 4);
            lot7p_read_handle(handle, &lot7p_tile_widths[FIRST], COUNT * 2);
            lot7p_read_handle(handle, &lot7p_tile_heights[FIRST], COUNT * 2);
            lot7p_read_handle(handle, &lot7p_tile_flags[FIRST], COUNT * 4);
            /* Pixel data follows a 16-byte header and eight bytes of
               dimensions and flags per tile. */
            offset = 16 + COUNT * 8;
            for (i = FIRST; i <= LAST; ++i) {
                lot7p_tile_archive[i] = archive;
                lot7p_tile_file_offset[i] = offset;
                lot7p_tile_length[i] = lot7p_tile_widths[i] * lot7p_tile_heights[i];
                offset += lot7p_tile_length[i];
                lot7p_total_tile_bytes += lot7p_tile_length[i];
            }
            lot7p_close_handle(handle);
            lot7p_archive_number = (unsigned long)lot7p_archive_number + 1;
        }
    } while (archive != lot7p_archive_number);

    /* Retry smaller blocks in 64 KiB steps. */
    lot7p_cache_size = lot7p_total_tile_bytes;
    while ((lot7p_cache_base = (unsigned long)lot7p_allocate_memory(lot7p_cache_size)) == 0)
        lot7p_cache_size -= 65536UL;

    i = 0;
    do {
        j = 15;
        goto test_width;
        do {
            if (--j <= 0)
                break;
        test_width:
            ;
        } while ((1L << j) > lot7p_tile_widths[i]);
        lot7p_tile_log_size[i] = j;
        j = 15;
        goto test_height;
        do {
            if (--j <= 0)
                break;
        test_height:
            ;
        } while ((1L << j) > lot7p_tile_heights[i]);
        lot7p_tile_log_size[i] += j << 4;
    } while (++i < 4096);
    lot7p_archive_handle = -1;
    lot7p_open_archive = -1;
    result = 0;
finish:
    release_art_frame(result);
    lot7p_return_five();
}

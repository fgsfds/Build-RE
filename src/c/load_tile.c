// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "tileart.h"

extern int lot7p_open_handle(const char *, unsigned, unsigned);
#pragma aux lot7p_open_handle parm caller [] value [eax] modify exact [eax ebx ecx edx]
extern int lot7p_close_handle(int);
#pragma aux lot7p_close_handle modify exact [eax]
extern void lot7p_allocate_tile(int);
#pragma aux lot7p_allocate_tile modify exact [eax]
extern unsigned long lot7p_seek_handle(int, unsigned long, int);
#pragma aux lot7p_seek_handle modify exact [eax edx ebx]
extern int lot7p_read_handle(int, void *, unsigned);
#pragma aux lot7p_read_handle modify exact [eax edx ebx]

/* Each exit shares the register restore with the serial installer. */
extern void lot7p_return_five(void);
#pragma aux lot7p_return_five aborts modify exact []

/* Retain the tile number in DI while switching archives. */
extern short keep_tile(short);
#pragma aux keep_tile = parm [di] value [di] modify exact []

void lot7p_load_tile(short tile)
{
    int archive, stage, index;
    unsigned offset;
    void *buffer;

    tile = keep_tile(tile);
    index = tile;
    offset = (unsigned)index * sizeof(long);
    /* The length and cache tables share a byte offset. */
    if (*(long *)((char *)&lot7p_tile_length + offset) <= 0)
        lot7p_return_five();
    if ((long)*(unsigned long *)((char *)&lot7p_tile_cache + offset) >= 0)
        lot7p_return_five();

    /* Expose archive I/O to the timer until the read completes. */
    stage = lot7p_diagnostic_stage;
    lot7p_diagnostic_stage = 9;
    archive = lot7p_tile_archive[index];
    if (archive != lot7p_open_archive) {
        if (lot7p_archive_handle != -1)
            lot7p_close_handle(lot7p_archive_handle);
        lot7p_open_archive = archive;
        lot7p_archive_name[7] = '0' + archive % 10;
        lot7p_archive_name[6] = '0' + (archive / 10) % 10;
        lot7p_archive_name[5] = '0' + (archive / 100) % 10;
        lot7p_archive_handle = lot7p_open_handle(lot7p_archive_name, 0x200, 0x100);
    }

    lot7p_allocate_tile(tile);
    lot7p_seek_handle(lot7p_archive_handle, lot7p_tile_file_offset[tile], 0);
    buffer = (void *)lot7p_tile_cache[tile];
    lot7p_read_handle(lot7p_archive_handle, buffer, lot7p_tile_length[tile]);
    lot7p_diagnostic_stage = stage;
    lot7p_return_five();
}

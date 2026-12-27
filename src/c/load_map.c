#include "maptypes.h"
#include "sprlist.h"
#include "stream.h"
#include "mapio.h"

extern struct stream *lot7p_map_file;
extern unsigned long lot7p_map_offsets[34];

extern int lot7p_seek_stream(struct stream *, unsigned long, int);
#pragma aux lot7p_seek_stream modify exact [eax edx ebx]
extern unsigned long lot7p_read_stream_items(unsigned char *, unsigned long, unsigned long, struct stream *);
#pragma aux lot7p_read_stream_items modify exact [eax edx ebx ecx]
extern void lot7p_fill_pattern(void *, unsigned, unsigned);
#pragma aux lot7p_fill_pattern parm [eax] [edx] [ecx] modify exact [eax edx ecx]

/* Keep the two position pointers in ESI and EDI across the stream calls.
   Neither constraint emits instructions. */
extern long *saved_y(long *);
#pragma aux saved_y = parm [esi] value [esi] modify exact []
extern long *saved_z(long *);
#pragma aux saved_z = parm [edi] value [edi] modify exact []

#define READ_ITEM(ptr, size) lot7p_read_stream_items((unsigned char *)(ptr), size, 1, lot7p_map_file)

int lot7p_load_map(unsigned map, long *x, long *y, long *z, short *angle, short *sector)
{
    short count;
    int i;

    y = saved_y(y);
    z = saved_z(z);
    if (lot7p_seek_stream(lot7p_map_file, lot7p_map_offsets[map], 0)) {
        lot7p_map_version = 4;
        return -1;
    }
    /* The archive path accepts the stored version and clears just
       128 bytes per visibility array via the byte-count entry. */
    READ_ITEM(&lot7p_map_version, 4);
    lot7p_reset_sprites();
    lot7p_fill_pattern(lot7p_sprite_visibility, 0, 128);
    lot7p_fill_pattern(lot7p_wall_visibility, 0, 128);

    READ_ITEM(x, 4);
    READ_ITEM(y, 4);
    READ_ITEM(z, 4);
    READ_ITEM(angle, 2);
    READ_ITEM(sector, 2);
    READ_ITEM(&lot7p_sector_count, 2);
    READ_ITEM(&lot7p_wall_count, 2);
    READ_ITEM(&count, 2);
    for (i = 0; i < lot7p_sector_count; ++i)
        READ_ITEM(&lot7p_sectors[i], sizeof(struct sector));
    for (i = 0; i < lot7p_wall_count; ++i)
        READ_ITEM(&lot7p_walls[i], sizeof(struct wall));
    for (i = 0; i < count; ++i) {
        READ_ITEM(&lot7p_sprites[i], sizeof(struct sprite));
        lot7p_link_sprite(lot7p_sprites[i].sector, lot7p_sprites[i].status);
    }
    return 0;
}

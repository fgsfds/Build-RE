#include "HUNT.H"

void initialize_hunt_mirrors(void)
{
    long i;
    /* Mirrored floors use tile 7059 without a visible texture. */
    mirror_count = 0;
    tile_width[7059] = 0;
    tile_height[7059] = 0;
    for (i = 0; i < numsectors; i++) {
        sectors[i].extra = 256;
        if (sectors[i].floorpicnum == 7059)
            mirror_sectors[mirror_count++] = i;
    }
    for (i = 0; i < 256; i++)
        mirror_palette[i] = i;
    make_palette_lookup(2, (char *)mirror_palette, 10, 10, 24, 1);
}

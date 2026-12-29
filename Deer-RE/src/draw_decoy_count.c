#include "HUNT.H"

void draw_decoy_count(unsigned level)
{
    long i, x;
    long count, scale, tile;
    count = get_decoy_count();
    switch (level) {
        case 0:
            tile = 1723;
            scale = 0x6000;
            break;
        case 1:
        case 2:
        case 3:
            tile = 1724;
            scale = 0x6000;
            break;
        default:
            return;
    }
    i = 0;
    if (i < count) {
        x = 216L << 16;
        do {
            rotate_sprite(x, 184L << 16, scale, 0, tile, 0, 0, 138, 0, 0, screen_width,
                          screen_height);
            x += 13L << 16;
            i++;
        } while (i < count);
    }
}

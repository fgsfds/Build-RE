#include "SCOPE.H"

void draw_hunt_scope(int x, int y)
{
    int i, j;
    unsigned char *src, *dst;
    if (!scope_prepared)
        prepare_hunt_scope();
    if (tile_data[7050] && framebuffer) {
        src = framebuffer;
        dst = tile_data[7050];
        for (i = 0; i < scope_width; i++)
            for (j = 0; j < scope_height; j++) {
                if (*dst != 255)
                    *dst = *(src + scope_offset + i * bytesperline + j);
                ++dst;
            }
        rotate_sprite(x << 16, y << 16, 0xe000, 512, 7050, 0, 0, 6, view_x1, view_y1, view_x2,
                      view_y2);
        rotate_sprite(x << 16, y << 16, 0xe000, 512, 7050, -8, 0, 7, view_x1, view_y1, view_x2,
                      view_y2);
        rotate_sprite(x << 16, y << 16, 0x8000, 0, 7063, -24, 0, 35, view_x1, view_y1, view_x2,
                      view_y2);
    }
}

#include "WEAPONS.H"

void draw_scope_reticle(void)
{
    rotate_sprite(160L << 16, 100L << 16, 0x8000, 0, 7063, -24, 0, 35, view_x1, view_y1,
                  view_x2, view_y2);
}

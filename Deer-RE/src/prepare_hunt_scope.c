#include "SCOPE.H"

void prepare_hunt_scope(void)
{
    int delta, x, y;
    unsigned char *data;
    scope_prepared = 0;
    if (tile_data[7050]) {
        view_width = view_x2 - view_x1 + 1;
        view_height = view_y2 - view_y1 + 1;
        if (view_width > scope_width && view_height > scope_height) {
            delta = bytesperline - view_width;
            if (delta < 0)
                report_error(scope_error);
            delta /= 2;
            scope_offset = bytesperline * view_height / 2;
            scope_offset -= bytesperline >> 1;
            scope_offset -= delta;
            scope_offset -= (scope_height >> 1) * bytesperline;
            scope_offset -= scope_width >> 1;
            copy_tile_piece(7051, 0, 0, tile_width[7051], tile_height[7051], 7050, 0, 0);
            data = tile_data[7050];
            if (data) {
                for (x = 0; x < scope_width; x++)
                    for (y = 0; y < scope_height; y++) {
                        if (*data == 0)
                            *data = 255;
                        ++data;
                    }
                scope_prepared = 1;
            }
        }
    }
}

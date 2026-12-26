#include "HUNT.H"

void draw_range_clock(void)
{
    unsigned ones, tens;
    ones = range_minutes % 10;
    tens = range_minutes / 10;
    rotate_sprite(292L << 16, 184L << 16, 0x4400, 0, tens + 1657, 0, 0, 138, 0, 0, screen_width,
                  screen_height);
    rotate_sprite(296L << 16, 184L << 16, 0x4400, 0, ones + 1657, 0, 0, 138, 0, 0, screen_width,
                  screen_height);
    ones = range_seconds % 10;
    tens = range_seconds / 10;
    rotate_sprite(302L << 16, 184L << 16, 0x4400, 0, tens + 1657, 0, 0, 138, 0, 0, screen_width,
                  screen_height);
    rotate_sprite(306L << 16, 184L << 16, 0x4400, 0, ones + 1657, 0, 0, 138, 0, 0, screen_width,
                  screen_height);
}

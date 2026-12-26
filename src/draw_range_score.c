#include "HUNT.H"

void draw_range_score(unsigned score)
{
    unsigned ones, tens, hundreds, thousands, tenthousands;
    ones = score % 10;
    tens = (score % 100) / 10;
    hundreds = (score % 1000) / 100;
    thousands = (score % 10000) / 1000;
    tenthousands = (score % 100000) / 10000;
    rotate_sprite(243L << 16, 185L << 16, 0x5800, 0, 1657 + ones, 0, 0, 202, 0, 0, screen_width,
                  screen_height);
    rotate_sprite(235L << 16, 185L << 16, 0x5800, 0, 1657 + tens, 0, 0, 202, 0, 0, screen_width,
                  screen_height);
    rotate_sprite(227L << 16, 185L << 16, 0x5800, 0, 1657 + hundreds, 0, 0, 202, 0, 0,
                  screen_width, screen_height);
    rotate_sprite(219L << 16, 185L << 16, 0x5800, 0, 1657 + thousands, 0, 0, 202, 0, 0,
                  screen_width, screen_height);
    rotate_sprite(211L << 16, 185L << 16, 0x5800, 0, 1657 + tenthousands, 0, 0, 202, 0, 0,
                  screen_width, screen_height);
}

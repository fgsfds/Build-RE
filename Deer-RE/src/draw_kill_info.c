#include "HUNT.H"
#include "USERDEFS.H"

void draw_kill_info(void)
{
    unsigned ones, tens, hundreds;
    if (kill_icon <= 0 || kill_weight < 0 || kill_distance < 0)
        return;
    rotate_sprite(39L << 16, 185L << 16, 0x8000, 0, kill_icon, 0, 0, 202, 0, 0, screen_width,
                  screen_height);
    if (ud.level_number >= 4)
        return;
    ones = kill_weight % 10;
    tens = (kill_weight % 100) / 10;
    hundreds = (kill_weight % 1000) / 100;
    rotate_sprite(64L << 16, 180L << 16, 0x4800, 0, ones + 1657, 0, 0, 202, 0, 0, screen_width,
                  screen_height);
    if (hundreds != 0 || tens > 0)
        rotate_sprite(58L << 16, 180L << 16, 0x4800, 0, tens + 1657, 0, 0, 202, 0, 0,
                      screen_width, screen_height);
    if (hundreds > 0)
        rotate_sprite(52L << 16, 180L << 16, 0x4800, 0, hundreds + 1657, 0, 0, 202, 0, 0,
                      screen_width, screen_height);
    ones = kill_distance % 10;
    tens = (kill_distance % 100) / 10;
    rotate_sprite(64L << 16, 190L << 16, 0x4800, 0, ones + 1657, 0, 0, 202, 0, 0, screen_width,
                  screen_height);
    if (tens > 0)
        rotate_sprite(58L << 16, 190L << 16, 0x4800, 0, tens + 1657, 0, 0, 202, 0, 0,
                      screen_width, screen_height);
}

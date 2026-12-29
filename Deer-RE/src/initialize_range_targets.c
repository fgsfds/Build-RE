#include "HUNT.H"
#include "USERDEFS.H"

void initialize_range_targets(void)
{
    int i, found;
    range_tick_clock = 0;
    range_seconds = 0;
    range_minutes = 0;
    range_state = 0;
    range_hits = 0;
    if (ud.level_number >= 4) {
        for (i = 0; i < 4096; i++) {
            found = 0;
            switch (sprites[i].picnum) {
                case 7110:
                    sprites[i].xrepeat = 18;
                    sprites[i].yrepeat = 24;
                    found = 1;
                    break;
                case 7111:
                    sprites[i].xrepeat = 13;
                    sprites[i].yrepeat = 14;
                    found = 1;
                    break;
                case 7112:
                    sprites[i].xrepeat = 22;
                    sprites[i].yrepeat = 16;
                    found = 1;
                    break;
                case 1076:
                    sprites[i].cstat = 257;
                    break;
            }
            if (found) {
                change_sprite_status(i, 808);
                sprites[i].cstat = 273;
                sprites[i].xvel = random_target_speed();
                sprites[i].yvel = 1;
                sprites[i].extra = 0;
            }
        }
        range_tick_clock = 0;
        range_seconds = 0;
        range_minutes = 3;
        range_state = 0;
    }
}

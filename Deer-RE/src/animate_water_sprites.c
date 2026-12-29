#include "WEAPONS.H"

void animate_water_sprites(void)
{
    int i, index;
    if (hunt_tick(2)) {
        for (i = 0; i < water_count; i++) {
            index = water_sprites[i].sprite;
            if (index < 0 || index >= 4096)
                print_notice(water_sprite_error);
            else if (water_phase < 0 || water_phase >= 6)
                print_notice(water_phase_error);
            else
                sprites[index].xrepeat = water_sprites[i].xrepeat + water_wave[water_phase];
        }
        ++water_phase;
        if (water_phase >= 6)
            water_phase = 0;
    }
}

#include "WEAPONS.H"

void initialize_scope_sprites(void)
{
    int i, sect;
    water_count = 0;
    for (i = 0; i < 4096; i++) {
        water_sprites[i].sprite = -1;
        sect = sprites[i].sectnum;
        if (sect >= 0 && sect < (int)numsectors && (sprites[i].cstat & 2) &&
            (sectors[sect].floorstat & 1)) {
            water_sprites[water_count].xrepeat = sprites[i].xrepeat;
            water_sprites[water_count].sprite = i;
            ++water_count;
        }
    }
    water_phase = 0;
}

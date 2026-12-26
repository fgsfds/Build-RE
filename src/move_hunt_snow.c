#include "HUNT.H"

void move_hunt_snow(void)
{
    int i, next, k, valid;
    short selected, sector;
    long x, y, z;
    struct player_record *ps;
    struct sprite_record *s;
    check_player_pointer(&players[screenpeek], snow_player_label);
    ps = &players[screenpeek];
    for (i = headspritestat[801]; i >= 0; i = next) {
        next = nextspritestat[i];
        s = &sprites[i];
        z = s->z + 768;
        sector = s->sectnum;
        s->z = z;
        if (sector < 0 || sector >= numsectors)
            print_notice(snow_sector_error);
        else if (s->z > sectors[sector].floorz) {
            x = ps->posx + (hunt_random() & 16383) - 8192;
            y = (hunt_random() & 16383) + ps->posy - 8192;
            selected = -1;
            z = -102400;
            for (k = 0; k < numsectors; k++) {
                if (inside(x, y, k)) {
                    if (k < 0 || k >= numsectors)
                        valid = 0;
                    else
                        valid = 1;
                    if (valid) {
                        selected = k;
                        break;
                    }
                }
            }
            if (selected >= 0 && selected < numsectors) {
                s->x = x;
                s->y = y;
                s->z = z;
                change_sprite_sector(i, selected);
                if (selected != s->sectnum)
                    print_notice(snow_change_error);
            }
        }
    }
}

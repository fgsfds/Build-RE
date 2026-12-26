#include "HUNT.H"
#include "HUNTABS.H"

int get_current_menu(void);
#pragma aux get_current_menu modify exact [eax]
void store_slot(unsigned index, unsigned value);
#pragma aux store_slot modify exact [eax edx]

void render_hunt_status(void)
{
    short wind;
    int difference, random;
    check_player(myconnectindex, status_player_label);
    if ((players[myconnectindex].game_mode & 4) && get_current_menu() == 300)
        return;
    difference = players[myconnectindex].ang - players[screenpeek].oang;
    difference = klabs(difference);
    if (difference > 16)
        status_flags = 2;
    wind = get_hunt_wind_angle();
    random = hunt_random() & 1023;
    if (random < 64) {
        wind += random - 32;
        wind &= 2047;
        status_flags = 4;
    }
    if (status_flags != 0) {
        store_slot(3, status_frames++);
        if (level_number < 4)
            rotate_sprite(0, 166L << 16, 0x8000, 0, 1647, 4, 0, 218, 0, 0, screen_width,
                          screen_height);
        else
            rotate_sprite(0, 166L << 16, 0x8000, 0, 1710, 4, 0, 218, 0, 0, screen_width,
                          screen_height);
        draw_kill_info();
        if (level_number > 0 && level_number < 4)
            rotate_sprite(216L << 16, 166L << 16, 0x8000, 0, 1725, 4, 0, 218, 0, 0,
                          screen_width, screen_height);
        draw_hunt_ammo();
        rotate_sprite(155L << 16, 185L << 16, 0x8000, wind, 1637, 0, 0, 138, 0, 0, screen_width,
                      screen_height);
        if (level_number < 4)
            rotate_sprite(301L << 16, 183L << 16, 0x8000, players[screenpeek].ang, 1638, 0, 0,
                          138, 0, 0, screen_width, screen_height);
        if (level_number > 3)
            draw_range_clock();
        draw_decoy_count(level_number);
        if (level_number > 3)
            draw_range_score(range_score);
        status_flags = 0;
    }
}

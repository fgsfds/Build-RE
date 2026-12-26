#include "HUNT.H"

int get_pistol_ammo(void);
#pragma aux get_pistol_ammo modify exact [eax]
int get_rifle_ammo(void);
#pragma aux get_rifle_ammo modify exact [eax]
int get_shotgun_ammo(void);
#pragma aux get_shotgun_ammo modify exact [eax]
int get_bow_ammo(void);
#pragma aux get_bow_ammo modify exact [eax]

void draw_hunt_ammo(void)
{
    int ammo = 0;
    check_player(myconnectindex, ammo_player_label);
    switch (players[myconnectindex].range_weapon) {
        case 0:
            ammo = get_pistol_ammo();
            break;
        case 1:
        case 2:
            ammo = get_rifle_ammo();
            break;
        case 3:
            ammo = get_shotgun_ammo();
            break;
        case 4:
            ammo = get_bow_ammo();
            break;
    }
    rotate_sprite(97L << 16, 187L << 16, 0x8000, 0, ammo + 1711, 0, 0, 138, 0, 0, screen_width,
                  screen_height);
}

#include "WEAPONS.H"

void initialize_shotgun(void)
{
    shotgun_first = 1;
    set_shotgun_state(0);
    shotgun_ammo = 6;
    shotgun_loaded = 0;
}

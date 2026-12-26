#include "WEAPONS.H"

void switch_bow_ammo(void)
{
    if (bow_state == 0) {
        hunt_quote(0x4000);
        bow_loaded = 0;
        if (bow_state == 0)
            set_bow_state(4);
        bow_ammo = (bow_ammo == 0);
        weapon_notice(16);
    }
}

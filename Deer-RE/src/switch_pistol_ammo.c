#include "WEAPONS.H"

void switch_pistol_ammo(void)
{
    if (pistol_state == 0) {
        hunt_quote(0x4000);
        pistol_loaded = 0;
        if (pistol_state == 0)
            set_pistol_state(10);
        pistol_ammo = (pistol_ammo == 2) + 2;
        weapon_notice(16);
    }
}

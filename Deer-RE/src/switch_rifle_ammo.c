#include "WEAPONS.H"

void switch_rifle_ammo(void)
{
    if (rifle_state == 0 || rifle_state == 5) {
        hunt_quote(0x4000);
        rifle_loaded = 0;
        reload_rifle();
        rifle_ammo = (rifle_ammo == 4) + 4;
        weapon_notice(16);
    }
}

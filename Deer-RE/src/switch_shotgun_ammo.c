#include "WEAPONS.H"

void switch_shotgun_ammo(void)
{
    if (shotgun_state == 0 || shotgun_state == 5) {
        hunt_quote(0x4000);
        shotgun_loaded = 0;
        reload_shotgun();
        shotgun_ammo = (shotgun_ammo == 6) + 6;
        weapon_notice(16);
    }
}

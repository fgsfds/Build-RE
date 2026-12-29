#include "WEAPONS.H"

void reload_pistol(void)
{
    if (pistol_state == 0 && pistol_loaded != 6)
        set_pistol_state(10);
}

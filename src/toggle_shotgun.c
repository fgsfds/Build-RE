#include "WEAPONS.H"

void toggle_shotgun(void)
{
    if (shotgun_state == 0)
        set_shotgun_state(1);
    else
        set_shotgun_state(3);
}

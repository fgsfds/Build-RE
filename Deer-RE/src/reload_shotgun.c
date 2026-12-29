#include "WEAPONS.H"

void reload_shotgun(void)
{
    int mode;
    if (shotgun_state == 0 || shotgun_state == 5) {
        mode = shotgun_state;
        if (shotgun_first) {
            if (set_shotgun_state(7) == 7)
                shotgun_frames[10].next = mode;
            shotgun_first = 0;
        } else {
            if (set_shotgun_state(11) == 11)
                shotgun_frames[14].next = mode;
        }
    }
}

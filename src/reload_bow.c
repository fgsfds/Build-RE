#include "WEAPONS.H"

void reload_bow(void)
{
    if (bow_state == 0 && bow_loaded != 1)
        set_bow_state(4);
}

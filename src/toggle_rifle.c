#include "WEAPONS.H"

void toggle_rifle(void)
{
    if (rifle_state == 0)
        set_rifle_state(1);
    else
        set_rifle_state(3);
}

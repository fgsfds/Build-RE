#include "WEAPONS.H"

void reload_rifle(void)
{
    int mode;
    if (rifle_state == 0 || rifle_state == 5) {
        mode = rifle_state;
        if (rifle_first) {
            if (set_rifle_state(7) == 7)
                rifle_frames[11].next = mode;
            rifle_first = 0;
        } else {
            if (set_rifle_state(12) == 12)
                rifle_frames[16].next = mode;
        }
    }
}

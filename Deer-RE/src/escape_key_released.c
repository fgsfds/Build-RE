/* Report an Escape release once after observing a press. */
#include "MENU.H"

extern volatile unsigned char KB_KeyDown[128];

int escape_key_released(void)
{
    if (KB_KeyDown[1]) {
        escape_latch = 1;
        return 0;
    }
    if (escape_latch) {
        escape_latch = 0;
        return 1;
    }
    return 0;
}

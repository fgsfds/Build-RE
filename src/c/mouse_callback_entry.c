#include "mouse.h"

/* The far entry reloads DS. Test the full event dword and pass both
   words of the far address on the stack after the four register arguments. */
void __far __loadds lot7p_mouse_callback_entry(int event, int buttons, int x, int y, int segment)
{
    void __far * volatile packet;

    if (lot7p_mouse_callback) {
        if ((volatile int)event & 0xff80)
            packet = (void *)((segment & 0xffff) << 4);
        else
            packet = 0;
        lot7p_mouse_callback(event, buttons, x, y, packet);
    }
}

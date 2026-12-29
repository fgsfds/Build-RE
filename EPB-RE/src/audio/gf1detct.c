#include "gf1drv.h"

/* Both port selectors wrap at 16 bits before the I/O calls. */
int gf1_detect_card(unsigned short base)
{
    unsigned short write_port = base + 8;
    unsigned short read_port = base + 10;

    outp(write_port, 0xaa);
    if (inp(read_port) != 0xaa)
        goto fail;
    outp(write_port, 0x55);
    if (inp(read_port) != 0x55)
        goto fail;
    return 1;
fail:
    return 0;
}

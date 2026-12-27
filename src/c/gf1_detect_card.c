#include "voiceio.h"

/* The GF1 responds to both complementary bytes at the readback port. */
int lot7p_gf1_detect_card(unsigned short base)
{
    unsigned short write_port = base + 8;
    unsigned short read_port = base + 10;

    lot7p_write_port_byte(write_port, 0xaa);
    if (lot7p_read_port_byte(read_port) != 0xaa)
        goto fail;
    lot7p_write_port_byte(write_port, 0x55);
    if (lot7p_read_port_byte(read_port) != 0x55)
        goto fail;
    return 1;
fail:
    return 0;
}

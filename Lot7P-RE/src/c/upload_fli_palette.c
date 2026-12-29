#include "voiceio.h"

/* The FLI palette chunk begins with four bytes of packet information.
   This player always writes a complete 256-color palette. */
void lot7p_upload_fli_palette(const unsigned char *chunk)
{
    unsigned i;

    lot7p_write_port_byte(0x3c8, 0);
    i = 0;
    do {
        lot7p_write_port_byte(0x3c9, chunk[4 + i * 3]);
        lot7p_write_port_byte(0x3c9, chunk[5 + i * 3]);
        lot7p_write_port_byte(0x3c9, chunk[6 + i * 3]);
    } while (++i < 256);
    /* Reset the attribute flip-flop, clear overscan and enable display. */
    lot7p_read_port_byte(0x3da);
    lot7p_write_port_byte(0x3c0, 0x11);
    lot7p_write_port_byte(0x3c0, 0);
    lot7p_write_port_byte(0x3c0, 0x20);
}

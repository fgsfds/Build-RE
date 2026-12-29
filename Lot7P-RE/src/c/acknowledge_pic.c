#include "voiceio.h"

/* A slave IRQ requires an end-of-interrupt command on both PICs. */
void lot7p_acknowledge_pic(unsigned short irq)
{
    if (irq > 7)
        lot7p_write_port_byte(0xa0, 0x20);
    lot7p_write_port_byte(0x20, 0x20);
}

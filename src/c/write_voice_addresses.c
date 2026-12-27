#include "gfvoice.h"

extern void lot7p_gf1_set_address(int, unsigned long, int, int);

void lot7p_write_voice_addresses(int voice, unsigned long address, int low, int high)
{
    struct gf1_voice *v = &lot7p_voice_records[voice];
    unsigned long step;

    lot7p_gf1_set_address(voice, address, low, high);
    /* A paired 16-bit channel uses word addresses. */
    if (v->flags & 8) {
        if (v->flags & 1)
            step = v->channel_bytes;
        else
            step = v->channel_bytes >> 1;
        lot7p_gf1_set_address(v->partner.all >> 16, address + step, low, high);
    }
}

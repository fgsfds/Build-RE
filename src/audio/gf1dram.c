#include "gf1drv.h"
#include "gf1lock.h"

/* The 24-bit DRAM address uses a 16-bit offset and an 8-bit page. */
unsigned char gf1_peek(unsigned long address)
{
    unsigned char value;

    save_flags();
    gf1_enter1();
    outp(gf1_register_select, 0x43);
    outpw(gf1_data_low, address);
    outp(gf1_register_select, 0x44);
    outp(gf1_data_high, (unsigned char)((address >> 16) & 0xff));
    value = inp(gf1_dram_io);
    gf1_leave();
    restore_flags();
    return value;
}

void gf1_poke(unsigned long address, unsigned char value)
{
    save_flags();
    gf1_enter1();
    outp(gf1_register_select, 0x43);
    outpw(gf1_data_low, address);
    outp(gf1_register_select, 0x44);
    outp(gf1_data_high, (unsigned char)((address >> 16) & 0xff));
    outp(gf1_dram_io, value);
    gf1_leave();
    restore_flags();
}

/* Advance the page on offset wrap. For 16-bit samples only the high
 * byte carries the sign bit, even when a sample straddles a page.
 * The source covers length bytes. A zero count reads nothing. */
void gf1_poke_block(unsigned char *source, unsigned long address, unsigned long length,
                    unsigned char control)
{
    unsigned short offset;
    unsigned char flip, page, samples_16, high, value;

    samples_16 = control & 0x40;
    high = 0;
    offset = address;
    page = address >> 16;
    flip = (control & 0x80) ? (unsigned char)0x80 : (unsigned char)0;

    save_flags();
    gf1_enter1();
    while (length) {
        outp(gf1_register_select, 0x44);
        outp(gf1_data_high, page++);
        do {
            outp(gf1_register_select, 0x43);
            outpw(gf1_data_low, offset++);
            value = *source++;
            if (samples_16) {
                if (high)
                    value ^= flip;
                high ^= 1;
            } else
                value ^= flip;
            outp(gf1_dram_io, value);
        } while (--length && offset);
    }
    gf1_leave();
    restore_flags();
}

/* Probe two addresses 32 bytes apart, then check whether this bank
 * aliases an earlier one. The first bank returns 1, later banks 2.
 * Failed readback deliberately returns without restoring the probes. */
unsigned char gf1_good_dram(unsigned long address)
{
    unsigned long other, test, offset;
    unsigned char saved_other, saved_test;
    unsigned short bank, i;
    unsigned char saved;

    other = address ^ 0x20;
    saved = gf1_peek(address);
    saved_other = gf1_peek(other);

    gf1_poke(address, 0x55);
    gf1_poke(other, 0);
    if (gf1_peek(address) != 0x55)
        return 0;
    gf1_poke(address, 0);
    gf1_poke(other, 0x55);
    if (gf1_peek(address) != 0)
        return 0;
    gf1_poke(address, 0xaa);
    gf1_poke(other, 0);
    if (gf1_peek(address) != 0xaa)
        return 0;
    gf1_poke(address, 0xff);
    gf1_poke(other, 0);
    if (gf1_peek(address) != 0xff)
        return 0;

    if (address <= 0x3ffff) {
        gf1_poke(address, saved);
        gf1_poke(other, saved_other);
        return 1;
    }

    bank = address >> 18;
    offset = address & 0x3ffff;
    for (i = 0; i != 4; i++) {
        if (i == bank)
            break;
        test = ((unsigned long)i << 18) | offset;
        saved_test = gf1_peek(test);
        gf1_poke(test, 0xaa);
        gf1_poke(other, 0);
        if (gf1_peek(address) == 0xaa) {
            gf1_poke(address, saved);
            gf1_poke(other, saved_other);
            return 0;
        }
        gf1_poke(test, saved_test);
    }
    gf1_poke(address, saved);
    gf1_poke(other, saved_other);
    return 2;
}

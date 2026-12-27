/* Recovered from the Gravis GF1ADDR member of Deer 1.06 AUDIO_WF.LIB. */
#include "gf1drv.h"

/* In 16-bit mode the low 18 bits address words within a 256 KiB bank. */
long convert_to_16bit(long addr)
{
    long bank = addr & ~0x3ffff;
    addr &= 0x3ffff;
    addr >>= 1;
    return addr | bank;
}

unsigned long make_physical_address(unsigned short low, unsigned short high, unsigned char flags)
{
    unsigned short page, offset;
    unsigned long addr;

    page = (high & 0x1fff) >> 9;
    offset = ((high & 0x1ff) << 7) | ((low >> 9) & 0x7f);
    addr = ((unsigned long)page << 16) + offset;
    if (flags & 1) {
        unsigned long bank = addr & 0xc0000;
        addr <<= 1;
        addr &= 0x3ffff;
        addr |= bank;
    }
    return addr;
}

void gf1_set_addr_regs(int voice, unsigned long addr, int low_reg, int high_reg)
{
    unsigned short high, low;

    save_flags();
    gf1_enter1();
    high = (addr >> 7) & 0x1fff;
    low = (addr & 0x7f) << 9;
    outp(gf1_page_register, voice);
    outp(gf1_register_select, high_reg);
    outpw(gf1_data_low, high);
    outp(gf1_register_select, low_reg);
    outpw(gf1_data_low, low);
    gf1_leave();
    restore_flags();
}

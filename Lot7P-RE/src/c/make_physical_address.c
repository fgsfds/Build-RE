/* Decode the GF1 address registers. In 16-bit mode double the word
   offset within the selected 256 KiB bank, preserving bits 18 and 19. */
unsigned long lot7p_make_physical_address(unsigned short low, unsigned short high, unsigned char flags)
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

/* The next entry supplies the two original alignment bytes. */
void lot7p_end_pack(void) {}

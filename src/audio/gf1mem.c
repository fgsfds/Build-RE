/* Recovered from the Gravis GF1MEM member of Deer 1.06 AUDIO_WF.LIB. */
#include "gf1drv.h"
#include "gf1abi.h"

#define BANK_SIZE 0x40000UL
#define BLOCK_SIZE 32
#define NO_BLOCK 0xffffffffUL
#define USED 1

/* Each 256 KiB bank keeps its own list. The 15-byte header is on the
 * card and the rest of the first 32 bytes aligns the sample data. */
#pragma pack(1)
struct block {
    unsigned long size;
    unsigned long next, prev;
    unsigned short reserved;
    unsigned char flags;
};
#pragma pack()
typedef char gf1_block_size[sizeof(struct block) == 15 ? 1 : -1];

extern volatile unsigned char gf1_mem_init_data;
static unsigned short bank;

void gf1_write_block(unsigned long address, struct block *block)
{
    unsigned i;
    unsigned char *p;

    save_flags();
    gf1_enter1();
    p = (unsigned char *)block;
    for (i = 0; i < sizeof(*block); i++)
        gf1_poke(address++, *p++);
    gf1_leave();
    restore_flags();
}

void gf1_read_block(unsigned long address, struct block *block)
{
    unsigned i;
    unsigned char *p;

    save_flags();
    gf1_enter1();
    p = (unsigned char *)block;
    for (i = 0; i < sizeof(*block); i++)
        *p++ = gf1_peek(address++);
    gf1_leave();
    restore_flags();
}

int gf1_mem_init(void)
{
    struct block block;
    int i;
    unsigned long address;

    gf1_mem_init_data = 1;
    bank = 0;
    for (i = 0; i < 4; i++) {
        address = i * BANK_SIZE;
        if (gf1_good_dram(address)) {
            bank |= 1 << i;
            block.flags = 0;
            block.size = BANK_SIZE;
            block.next = NO_BLOCK;
            block.prev = NO_BLOCK;
            block.reserved = 0;
            gf1_write_block(address, &block);
        }
    }
    if (!bank)
        return 6;
    gf1_poke(30, 0);
    gf1_poke(31, 0);
    return 0;
}

unsigned long gf1_malloc(unsigned long size)
{
    struct block block;
    unsigned long address, next;
    int i;

    /* Round sample bytes up to 32 and reserve the preceding header. */
    size = ((size + 31) & 0xffffe0UL) + BLOCK_SIZE;
    save_flags();
    gf1_enter1();
    for (i = 0; i < 4; i++) {
        if (!(bank & (1 << i)))
            continue;
        address = i * BANK_SIZE;
        for (; address != NO_BLOCK; address = block.next) {
            struct block tail;

            gf1_read_block(address, &block);
            if (!(block.flags & USED) && size <= block.size) {
                block.flags |= USED;
                /* A split needs space for both a header and sample data. */
                if (block.size - size < 2 * BLOCK_SIZE) {
                    gf1_write_block(address, &block);
                    gf1_leave();
                    restore_flags();
                    return address + BLOCK_SIZE;
                }
                tail.next = block.next;
                tail.prev = address;
                tail.size = block.size - size;
                tail.reserved = 0;
                tail.flags = 0;
                block.next = address + size;
                block.size = size;
                gf1_write_block(address, &block);
                gf1_write_block(block.next, &tail);
                if (tail.next != NO_BLOCK) {
                    next = tail.next;
                    gf1_read_block(next, &tail);
                    tail.prev = block.next;
                    gf1_write_block(next, &tail);
                }
                gf1_leave();
                restore_flags();
                return address + BLOCK_SIZE;
            }
        }
    }
    gf1_leave();
    restore_flags();
    return 0;
}

void gf1_free(unsigned long address)
{
    struct block block, prev, next;

    /* Merge backwards first. Reload the enlarged block before testing
     * its successor, since its forward link has changed. */
    address -= BLOCK_SIZE;
    save_flags();
    gf1_enter1();
    gf1_read_block(address, &block);
    if (block.prev != NO_BLOCK) {
        gf1_read_block(block.prev, &prev);
        if (!(prev.flags & USED)) {
            address = block.prev;
            prev.size += block.size;
            prev.next = block.next;
            if (prev.next != NO_BLOCK) {
                gf1_read_block(prev.next, &next);
                next.prev = address;
                gf1_write_block(prev.next, &next);
            }
            gf1_write_block(address, &prev);
            gf1_read_block(address, &block);
        }
    }
    if (block.next != NO_BLOCK) {
        gf1_read_block(block.next, &next);
        if (!(next.flags & USED)) {
            block.size += next.size;
            block.next = next.next;
            if (block.next != NO_BLOCK) {
                gf1_read_block(block.next, &next);
                next.prev = address;
                gf1_write_block(block.next, &next);
            }
        }
    }
    block.flags &= ~USED;
    gf1_write_block(address, &block);
    gf1_leave();
    restore_flags();
}

unsigned long gf1_mem_avail(void)
{
    struct block block;
    unsigned long total, address;
    int i;

    save_flags();
    gf1_enter1();
    total = 0;
    for (i = 0; i < 4; i++) {
        if (!(bank & (1 << i)))
            continue;
        address = i * BANK_SIZE;
        for (; address != NO_BLOCK; address = block.next) {
            gf1_read_block(address, &block);
            if (!(block.flags & USED))
                total += block.size;
        }
    }
    gf1_leave();
    restore_flags();
    return total;
}

unsigned long gf1_mem_largest_avail(void)
{
    struct block block;
    unsigned long largest, address;
    int i;

    save_flags();
    gf1_enter1();
    largest = 0;
    for (i = 0; i < 4; i++) {
        if (!(bank & (1 << i)))
            continue;
        address = i * BANK_SIZE;
        for (; address != NO_BLOCK; address = block.next) {
            gf1_read_block(address, &block);
            if (!(block.flags & USED) && largest < block.size)
                largest = block.size;
        }
    }
    gf1_leave();
    restore_flags();
    if (largest > BLOCK_SIZE)
        return largest - BLOCK_SIZE;
    return 0;
}

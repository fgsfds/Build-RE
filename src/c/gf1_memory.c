/* Adapted from Deer-RE's GF1MEM. See LICENSES/README.md. */
#include "gf1irq.h"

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

extern volatile unsigned char lot7p_voice_memory_initialized;
extern unsigned short lot7p_voice_banks;

extern unsigned char lot7p_test_voice_memory(unsigned);
extern void lot7p_voice_write(unsigned, unsigned);
extern void lot7p_voice_write_block(unsigned, const unsigned char *);
extern void lot7p_voice_read_block(unsigned, unsigned char *);

/* These register constraints emit no instructions. */
extern int bank_bit(int);
#pragma aux bank_bit = parm [eax] value [eax] modify exact []

int lot7p_initialize_voice_memory(void)
{
    struct block block;
    int i;
    unsigned long address;

    lot7p_voice_memory_initialized = 1;
    lot7p_voice_banks = 0;
    for (i = 0; i < 4; i++) {
        address = i * BANK_SIZE;
        if (lot7p_test_voice_memory(address)) {
            lot7p_voice_banks |= bank_bit(1) << i;
            block.size = BANK_SIZE;
            block.flags = 0;
            block.next = NO_BLOCK;
            block.prev = NO_BLOCK;
            block.reserved = 0;
            lot7p_voice_write_block(address, (const unsigned char *)&block);
        }
    }
    if (!lot7p_voice_banks)
        return 6;
    lot7p_voice_write(30, 0);
    lot7p_voice_write(31, 0);
    return 0;
}

unsigned long lot7p_allocate_voice_memory(unsigned long size)
{
    struct block block, tail;
    unsigned long address, next;
    int i;

    /* Round sample bytes up to 32 and reserve the preceding header. */
    size = ((size + 31) & 0xffffe0UL) + BLOCK_SIZE;
    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    for (i = 0; i < 4; i++) {
        if (!(lot7p_voice_banks & (1 << i)))
            continue;
        address = i * BANK_SIZE;
        for (;;) {
            if (address == NO_BLOCK)
                break;
            lot7p_voice_read_block(address, (unsigned char *)&block);
            if (!(block.flags & USED) && size <= block.size) {
                block.flags |= USED;
                /* A split needs space for both a header and sample data. */
                if (block.size - size < 2 * BLOCK_SIZE) {
                    lot7p_voice_write_block(address, (const unsigned char *)&block);
                    lot7p_leave_voice_critical();
                    lot7p_irq_restore();
                    return address + BLOCK_SIZE;
                }
                tail.next = block.next;
                tail.prev = address;
                tail.size = block.size - size;
                tail.reserved = 0;
                tail.flags = 0;
                block.next = address + size;
                block.size = size;
                lot7p_voice_write_block(address, (const unsigned char *)&block);
                lot7p_voice_write_block(block.next, (const unsigned char *)&tail);
                if (tail.next != NO_BLOCK) {
                    next = tail.next;
                    lot7p_voice_read_block(next, (unsigned char *)&tail);
                    tail.prev = block.next;
                    lot7p_voice_write_block(next, (const unsigned char *)&tail);
                }
                lot7p_leave_voice_critical();
                lot7p_irq_restore();
                return address + BLOCK_SIZE;
            }
            address = block.next;
        }
    }
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
    return 0;
}

void lot7p_free_voice_memory(unsigned long address)
{
    struct block block, prev, next;

    /* Merge backwards first. Reload the enlarged block before testing
     * its successor, since its forward link has changed. */
    address -= BLOCK_SIZE;
    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    lot7p_voice_read_block(address, (unsigned char *)&block);
    if (block.prev != NO_BLOCK) {
        lot7p_voice_read_block(block.prev, (unsigned char *)&prev);
        if (!(prev.flags & USED)) {
            address = block.prev;
            prev.size += block.size;
            prev.next = block.next;
            if (prev.next != NO_BLOCK) {
                lot7p_voice_read_block(prev.next, (unsigned char *)&next);
                next.prev = address;
                lot7p_voice_write_block(prev.next, (const unsigned char *)&next);
            }
            lot7p_voice_write_block(address, (const unsigned char *)&prev);
            lot7p_voice_read_block(address, (unsigned char *)&block);
        }
    }
    if (block.next != NO_BLOCK) {
        lot7p_voice_read_block(block.next, (unsigned char *)&next);
        if (!(next.flags & USED)) {
            block.size += next.size;
            block.next = next.next;
            if (block.next != NO_BLOCK) {
                lot7p_voice_read_block(block.next, (unsigned char *)&next);
                next.prev = address;
                lot7p_voice_write_block(block.next, (const unsigned char *)&next);
            }
        }
    }
    block.flags &= ~USED;
    lot7p_voice_write_block(address, (const unsigned char *)&block);
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
}

/* Both queries keep the bank index in EBX and the running size in ESI. */
extern int bank_index(int);
#pragma aux bank_index = parm [ebx] value [ebx] modify exact []
extern unsigned long memory_total(unsigned long);
#pragma aux memory_total = parm [esi] value [esi] modify exact []

/* The total includes each free block's header. */
unsigned long lot7p_voice_memory_available(void)
{
    struct block block;
    unsigned long total, address;
    int i;

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    total = memory_total(0);
    i = bank_index(0);
    do {
        if (lot7p_voice_banks & (1 << i)) {
            address = i * BANK_SIZE;
            for (;;) {
                if (address == NO_BLOCK)
                    break;
                lot7p_voice_read_block(address, (unsigned char *)&block);
                if (!(block.flags & USED))
                    total += block.size;
                address = block.next;
            }
        }
    } while (++i < 4);
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
    return total;
}

/* A single allocation can use only the space after the header. */
unsigned long lot7p_voice_memory_largest(void)
{
    struct block block;
    unsigned long largest, address;
    int i;

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    largest = memory_total(0);
    i = bank_index(0);
    do {
        if (lot7p_voice_banks & (1 << i)) {
            address = i * BANK_SIZE;
            for (;;) {
                if (address == NO_BLOCK)
                    break;
                lot7p_voice_read_block(address, (unsigned char *)&block);
                if (!(block.flags & USED) && largest < block.size)
                    largest = block.size;
                address = block.next;
            }
        }
    } while (++i < 4);
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
    if (largest > BLOCK_SIZE)
        return largest - BLOCK_SIZE;
    return 0;
}

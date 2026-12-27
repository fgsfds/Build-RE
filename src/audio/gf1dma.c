/* Recovered from the Gravis GF1DMA member of Deer 1.06 AUDIO_WF.LIB. */
#include "gf1drv.h"
#include "gf1abi.h"

extern unsigned char gf1_dma_latch[], gf1_channel_out, gf1_channel_in;
extern unsigned char gf1_dma_init_data;

static volatile int gf1_dma_active = 1;
#pragma pack(1)
struct transfer {
    unsigned short offset, page;
    unsigned long left, block, done;
    unsigned char command;
    unsigned short direction;
};
#pragma pack()
typedef char dma_record_size[sizeof(struct transfer) == 19 ? 1 : -1];

volatile struct transfer dma_parms;
static int gf1_dma_next_buffer(int direction);

static unsigned char gf1_set_channel_out(int channel)
{
    if (!gf1_dma_latch[channel])
        return 3;
    os_init_channel(0, channel);
    return 0;
}

static unsigned char gf1_set_channel_in(int channel)
{
    if (!gf1_dma_latch[channel])
        return 3;
    os_init_channel(1, channel);
    return 0;
}

int gf1_dma_init(void)
{
    unsigned char error;

    gf1_dma_init_data = 1;
    error = gf1_set_channel_out(gf1_channel_out);
    if (error)
        return error;
    error = gf1_set_channel_in(gf1_channel_in);
    if (error)
        return error;
    if (gf1_add_dma_handler(gf1_dma_next_buffer))
        return 8;
    gf1_dma_active = 0;
    return 0;
}

static void dram_xfer(unsigned long physical, unsigned long length, unsigned long address,
                      unsigned char control, unsigned short direction)
{
    dma_parms.page = (physical & 0xffff0000UL) >> 16;
    dma_parms.offset = physical;
    dma_parms.left = length;
    dma_parms.direction = direction;
    dma_parms.block = 0;
    dma_parms.done = 0;
    if (direction & 1) {
        if (!(control & 4) && gf1_channel_out >= 4) {
            address = convert_to_16bit(address);
            control |= 4;
        }
        outp(gf1_register_select, 0x42);
        outpw(gf1_data_low, (unsigned short)(address >> 4));
    } else if (gf1_channel_in >= 4) {
        address = convert_to_16bit(address);
        control |= 4;
    }
    dma_parms.command = control | 0x21;
    gf1_dma_next_buffer(direction);
}

/* The linear and physical addresses advance together when a transfer
 * starts with unaligned bytes sent through the DRAM port. */
struct dma_cursor {
    unsigned long physical;
    unsigned char *source;
};

int gf1_dram_xfer(struct gf1_dma_buff *buffer, unsigned long length, unsigned long address,
                 unsigned char control, unsigned short direction)
{
    unsigned short partial;
    struct dma_cursor cursor;

    save_flags();
    gf1_enter1();
    if (gf1_dma_active) {
        gf1_leave();
        restore_flags();
        return 7;
    }
    gf1_dma_active = 1;
    cursor.source = buffer->vptr;
    cursor.physical = buffer->paddr;
    if (direction & 1) {
        /* A word DMA channel cannot pair an odd source with an even
         * destination. Use the same port path for a short tail. */
        if (gf1_channel_out >= 4 && (cursor.physical & 1) && !(address & 1)) {
programmed:
            if (length)
                gf1_poke_block(cursor.source, address, length, control);
            gf1_flags |= 4;
            goto done;
        }
        partial = address & 31;
        if (partial) {
            partial = 32 - partial;
            if (partial > length)
                partial = length;
            gf1_poke_block(cursor.source, address, partial, control);
            length -= partial;
            address += partial;
            cursor.physical += partial;
            cursor.source += partial;
        }
        if (length < 32)
            goto programmed;
    }
    dram_xfer(cursor.physical, length, address, control, direction);
done:
    gf1_leave();
    restore_flags();
    return 0;
}

static int gf1_dma_next_buffer(int direction)
{
    unsigned long count;

    if (!gf1_dma_active)
        return 0;
    dma_parms.done += dma_parms.block;
    if (!dma_parms.left) {
        gf1_dma_active = 0;
        return 0;
    }
    /* The controller wraps at the end of the current page. */
    count = 0x10000UL - dma_parms.offset;
    if (count > dma_parms.left)
        count = dma_parms.left;
    dma_parms.block = count;
    save_flags();
    if (direction & 1) {
        os_pgm_dma(0, dma_parms.block, (dma_parms.command & 2) ? 0x44 : 0x48,
                   dma_parms.page, dma_parms.offset);
        outp(gf1_register_select, 0x41);
    } else {
        os_pgm_dma(1, dma_parms.block, 0x44, dma_parms.page, dma_parms.offset);
        outp(gf1_register_select, 0x49);
    }
    outp(gf1_data_high, dma_parms.command);
    gf1_delay();
    restore_flags();
    dma_parms.left -= count;
    dma_parms.offset += count;
    dma_parms.page++;
    return 1;
}

int gf1_wait_dma(void)
{
    long timeout = 120000;

    save_flags();
    while (gf1_dma_active && --timeout) {
        disable_interrupts();
        if ((inp(gf1_status_register) & 0x80) || (gf1_flags & 4)) {
            process_interrupt();
            disable_interrupts();
        }
        while (gf1_flags & 2) {
            gf1_flags &= ~2;
            process_interrupt();
            disable_interrupts();
        }
        gf1_delay();
    }
    restore_flags();
    if (gf1_dma_active && !timeout)
        return 9;
    return 0;
}

int gf1_dma_ready(void)
{
    return !gf1_dma_active;
}

void gf1_stop_dma(void)
{
    save_flags();
    if (gf1_dma_active) {
        gf1_dma_active = 0;
        if (dma_parms.direction & 1)
            os_stop_dma(0);
        else
            os_stop_dma(1);
        dma_parms.command &= ~0x21;
        outp(gf1_register_select, 0x41);
        outp(gf1_data_high, dma_parms.command);
        outp(gf1_register_select, 0x49);
        outp(gf1_data_high, dma_parms.command);
    }
    restore_flags();
}

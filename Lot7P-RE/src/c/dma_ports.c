/* SPDX-License-Identifier: GPL-2.0-or-later
 * Adapted from Apogee DMA.C by James R. Dose, February 4, 1994.
 * Copyright (C) 1994-1995 Apogee Software, Ltd.
 * Copyright (C) 1994 James R. Dose. All Rights Reserved.
 * Modified 2026-12-29 for Lot7P's fixed transfer mode, shared descriptor
 * table, error state and defined 32-bit length adjustment.
 * Free software under GPL version 2 or any later version, WITHOUT ANY WARRANTY.
 * See ../../LICENSES/GPL-2.0.txt and ../../LICENSES/README.md.
 */

struct lot7p_dma_channel {
    unsigned long available, word_channel, mask_port, mode_port;
    unsigned long flip_flop_port, page_port, address_port, count_port;
};

extern const struct lot7p_dma_channel lot7p_dma_channels[8];
extern volatile int lot7p_dma_error;
extern int lot7p_dma_validate_channel(int);
#pragma aux lot7p_dma_validate_channel parm [eax] value [eax] modify exact [eax]
extern unsigned inp(unsigned);
extern unsigned outp(unsigned, unsigned);
#pragma intrinsic(inp, outp)

typedef char dma_model[(sizeof(int) == 4 && sizeof(void *) == 4 &&
                        sizeof(struct lot7p_dma_channel) == 32 &&
                        (int)0x80000000U == (-2147483647 - 1) && (-1 >> 1) == -1) ? 1 : -1];

int lot7p_dma_program_transfer(int channel, char *address, int bytes)
{
    const struct lot7p_dma_channel *port;
    int addr;
    int select;
    int page, high, low;
    int count;
    int status = lot7p_dma_validate_channel(channel);

    if (status == 0) {
        port = &lot7p_dma_channels[channel];
        select = channel & 3;
        addr = (int)address;
        /* The controller stores one less than the unit count. Round an
         * odd byte count up before converting it to words. */
        if (port->word_channel == 1) {
            page = (addr >> 16) & 255;
            high = (addr >> 9) & 255;
            low = (addr >> 1) & 255;
            count = (int)((unsigned)bytes + 1U) >> 1;
            count--;
        } else {
            page = (addr >> 16) & 255;
            high = (addr >> 8) & 255;
            low = addr & 255;
            count = (int)((unsigned)bytes - 1U);
        }

        outp(port->mask_port, 4 | select);
        outp(port->flip_flop_port, 0);
        outp(port->mode_port, 0x58 | select);  /* Auto-initialize, read from memory. */
        outp(port->address_port, low);
        outp(port->address_port, high);
        outp(port->page_port, page);
        outp(port->count_port, count);
        outp(port->count_port, count >> 8);
        outp(port->mask_port, select);
    }
    return status;
}

char *lot7p_dma_current_address(int channel)
{
    const struct lot7p_dma_channel *port;
    unsigned long address = 0;
    int status = lot7p_dma_validate_channel(channel);

    if (status == 0) {
        port = &lot7p_dma_channels[channel];
        if (port->word_channel == 1) {
            address = (unsigned long)inp(port->address_port) << 1;
            address |= (unsigned long)inp(port->address_port) << 9;
            address |= (unsigned long)inp(port->page_port) << 16;
        } else {
            address = (unsigned long)inp(port->address_port);
            address |= (unsigned long)inp(port->address_port) << 8;
            address |= (unsigned long)inp(port->page_port) << 16;
        }
    }
    return (char *)address;
}

/* Keep status live across both port reads. This register constraint emits
 * no instruction and preserves the validator's volatile error contract. */
int hold_status(int);
#pragma aux hold_status = parm nomemory [ecx] value [ecx] modify exact nomemory []

int lot7p_dma_remaining_count(int channel)
{
    const struct lot7p_dma_channel *port;
    int status = 0;
    int count = 0;

    if (channel < 0 || channel > 7)
        status = 1;
    else if (lot7p_dma_channels[channel].available == 0)
        status = 2;
    status = hold_status(status);
    if (status == 0) {
        port = &lot7p_dma_channels[channel];
        outp(port->flip_flop_port, 0);
        count = inp(port->count_port);
        count += inp(port->count_port) << 8;
        if (port->word_channel == 1)
            count <<= 1;
    }
    lot7p_dma_error = status;
    return count;
}

/* Adapted from Deer-RE GF1DMA. See LICENSES/README.md. */
#include "gf1irq.h"
#include "gf1xfer.h"

extern void lot7p_upload_voice_data(unsigned char *, unsigned, unsigned, unsigned char);

/* The linear and physical addresses advance together when a transfer
 * starts with unaligned bytes sent through the DRAM port. */
struct dma_cursor {
    unsigned physical;
    unsigned char *source;
};

int lot7p_transfer_voice_data(struct dma_buffer *buffer, unsigned length, unsigned address,
                              unsigned char control, unsigned short direction)
{
    unsigned short partial;
    struct dma_cursor cursor;

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    if (lot7p_voice_busy) {
        lot7p_leave_voice_critical();
        lot7p_irq_restore();
        return 7;
    }
    lot7p_voice_busy = 1;
    cursor.source = buffer->source;
    cursor.physical = buffer->physical;
    if (direction & 1) {
        volatile unsigned char *channel = &lot7p_voice_selector_first;
        /* A word DMA channel cannot pair an odd source with an even
         * destination. Use the same port path for a short tail. */
        if (*channel >= 4 && (cursor.physical & 1) && !(address & 1)) {
programmed:
            if (length)
                lot7p_upload_voice_data(cursor.source, address, length, control);
            lot7p_voice_pending_flags |= 4;
            goto done;
        }
        partial = address & 31;
        if (partial) {
            partial = 32 - partial;
            if (partial > length)
                partial = length;
            lot7p_upload_voice_data(cursor.source, address, partial, control);
            address += partial;
            length -= partial;
            cursor.physical += partial;
            cursor.source += partial;
        }
        if (length < 32)
            goto programmed;
    }
    lot7p_start_dram_transfer(cursor.physical, length, address, control, direction);
done:
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
    return 0;
}

/* Preserve two bytes of alignment after the callee-cleanup return. */
void lot7p_transfer_voice_data_end(void) {}

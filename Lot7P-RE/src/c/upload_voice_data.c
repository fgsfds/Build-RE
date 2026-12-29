/* Adapted from Deer-RE GF1DRAM. See LICENSES/README.md. */
#include "voiceio.h"
#include "gf1irq.h"

extern unsigned sample_count(unsigned);
#pragma aux sample_count = parm [ebx] value [ebx] modify exact []
extern unsigned char *sample_cursor(unsigned char *);
#pragma aux sample_cursor = parm [esi] value [esi] modify exact []

/* Advance the page on offset wrap. For 16-bit samples only the high
 * byte carries the sign bit, even when a sample straddles a page. */
void lot7p_upload_voice_data(unsigned char *source, unsigned address, unsigned length,
                             unsigned char control)
{
    unsigned short offset;
    unsigned char flip, page, samples_16, high, value;
    unsigned out;

    source = sample_cursor(source);
    samples_16 = control & 0x40;
    high = 0;
    offset = address;
    page = address >> 16;
    flip = (control & 0x80) ? (unsigned char)0x80 : (unsigned char)0;

    length = sample_count(length);
    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    while (length) {
        lot7p_write_port_byte(lot7p_voice_select_port, 0x44);
        lot7p_write_port_byte(lot7p_voice_data_port, page++);
        do {
            lot7p_write_port_byte(lot7p_voice_select_port, 0x43);
            lot7p_write_port_word(lot7p_voice_address_port, offset++);
            value = *source++;
            if (samples_16) {
                if (high)
                    value ^= flip;
                high ^= 1;
            } else
                value ^= flip;
            out = 0;
            *(unsigned char *)&out = value;
            lot7p_write_port_byte(lot7p_voice_value_port, out);
        } while (--length && offset);
    }
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
}

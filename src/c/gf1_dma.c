/* The count reader follows the Gravis OS routines in Deer-RE.
   See LICENSES/README.md. */
#include "voiceio.h"

/* Keep both port reads inside the interrupt guard. With the default
   Watcom call effects POPF precedes the conversion to bytes. */
void lot7p_irq_off(void);
#pragma aux lot7p_irq_off = "pushf" "cli" modify []
void lot7p_irq_restore(void);
#pragma aux lot7p_irq_restore = "popf" modify []

#pragma pack(1)
struct voice_dma_channel {
    unsigned char mask;
    unsigned char unmask;
    unsigned char page_port;
    unsigned char reserved[2];
    unsigned short address_port;
    unsigned short count_port;
    unsigned short mask_port;
    unsigned short mode_port;
    unsigned short clear_port;
    unsigned short channel;
};
typedef char voice_dma_stride[sizeof(struct voice_dma_channel) == 17 ? 1 : -1];
#pragma pack()
extern volatile struct voice_dma_channel lot7p_voice_dma[2];

/* The validated callers pass byte selectors. The page table starts
   with eight words. Preserve the original low-byte read for the
   whole selector range within the initialized driver data. */
extern volatile unsigned char lot7p_dma_page_bytes[512];

/* Both controller paths finish with the count port in CX. */
extern unsigned short count_port(unsigned short);
#pragma aux count_port = parm [cx] value [cx] modify exact []

void lot7p_configure_voice_channel(unsigned, unsigned);
#pragma aux lot7p_configure_voice_channel parm [eax] [edx] modify exact [eax edx]
void lot7p_configure_voice_channel(unsigned index, unsigned channel)
{
    volatile struct voice_dma_channel *p = &lot7p_voice_dma[index];
    unsigned short local;
    unsigned short port;

    p->channel = channel;
    local = channel & 3;
    if ((int)channel <= 3) {
        p->mask_port = 0x0a;
        p->mode_port = 0x0b;
        p->clear_port = 0x0c;
        p->address_port = local + local;
        port = p->address_port;
        port |= 1;
    } else {
        p->mask_port = 0xd4;
        p->mode_port = 0xd6;
        p->clear_port = 0xd8;
        port = local << 2;
        p->address_port = port | 0xc0;
        port |= 0xc2;
    }
    p->count_port = count_port(port);
    p->unmask = local;
    p->mask = local | 4;
    p->page_port = lot7p_dma_page_bytes[channel * 2];
}

void lot7p_program_voice_dma(unsigned index, unsigned length, unsigned short mode,
                             unsigned short page, unsigned short offset)
{
    volatile struct voice_dma_channel *p = &lot7p_voice_dma[index];
    unsigned char low_count;
    unsigned char low_address;
    unsigned char high_address;
    unsigned char high_count;

    /* Program count minus one. Word channels round up to whole
       words and use the page's low bit as address bit 15. */
    mode |= p->channel & 3;
    if (p->channel >= 4) {
        if (length & 1)
            ++length;
        length -= 2;
        low_count = length >> 1;
        high_count = length >> 9;
        low_address = offset >> 1;
        high_address = offset >> 9;
        if (page & 1)
            high_address |= 0x80;
    } else {
        low_count = length - 1;
        high_count = (length - 1) >> 8;
        low_address = offset;
        high_address = offset >> 8;
    }

    lot7p_irq_off();
    lot7p_write_port_byte(p->mask_port, p->mask);
    lot7p_write_port_byte(p->mode_port, mode);
    lot7p_write_port_byte(p->clear_port, 0);
    lot7p_write_port_byte(p->address_port, low_address);
    lot7p_write_port_byte(p->address_port, high_address);
    lot7p_write_port_byte(p->page_port, page);
    lot7p_write_port_byte(p->clear_port, 0);
    lot7p_write_port_byte(p->count_port, low_count);
    lot7p_write_port_byte(p->count_port, high_count);
    lot7p_write_port_byte(p->mask_port, p->unmask);
    lot7p_irq_restore();
}

void lot7p_mask_voice_dma(unsigned index);
#pragma aux lot7p_mask_voice_dma parm [eax] modify exact [eax]
void lot7p_mask_voice_dma(unsigned index)
{
    volatile struct voice_dma_channel *p = lot7p_voice_dma + index;
    lot7p_write_port_byte(p->mask_port, p->mask);
}

/* Keep the channel index in EBX and the two port values in CL and EDX.
   These register constraints emit no instructions. */
extern unsigned char byte_low(unsigned char);
#pragma aux byte_low = parm [cl] value [cl] modify exact []
extern unsigned count_high(unsigned);
#pragma aux count_high = parm [edx] value [edx] modify exact []
extern unsigned channel_index(unsigned);
#pragma aux channel_index = parm [ebx] value [ebx] modify exact []

unsigned lot7p_voice_dma_remaining(unsigned index)
{
    volatile struct voice_dma_channel *p = &lot7p_voice_dma[channel_index(index)];
    unsigned char low;
    unsigned high;
    unsigned count;

    lot7p_irq_off();
    lot7p_write_port_byte(p->clear_port, 0);
    low = lot7p_read_port_byte(p->count_port);
    high = count_high(lot7p_read_port_byte(p->count_port));
    lot7p_irq_restore();
    high &= 0xff;

    count = 0;
    high <<= 8;
    *(unsigned char *)&count = byte_low(low);
    count += high;
    /* The hardware count is one less than the transfer length. Wrap
       at 16 bits before doubling the count on the word controller. */
    count = (count + 1) & 0xffff;
    if (p->channel >= 4)
        count += count;
    return count;
}

/* Request alignment of the last entry. Exclude this companion from coverage. */
void lot7p_voice_dma_remaining_end(void) {}

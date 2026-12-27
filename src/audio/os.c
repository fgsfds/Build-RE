#include "gf1sys.h"
#include "gf1lock.h"

extern short gf1_status;
unsigned _dos_open(const char *, unsigned, int *);
unsigned _dos_read(int, void __far *, unsigned, unsigned *);
unsigned _dos_close(int);
long lseek(int, long, int);
void _dos_setvect(unsigned, gf1_isr);
gf1_isr _dos_getvect(unsigned);

#pragma pack(1)
struct dma_channel {
    unsigned char disable, enable, page;
    unsigned short reserved;
    unsigned short address, count, mask, mode, flip_flop, channel;
};
struct irq_vector {
    unsigned short vector;
    gf1_isr previous;
};
#pragma pack()
/* EPB's OS member has two nonzero alignment bytes before the first
 * packed 16:32 vector at DATA+18. They are outside the port array. */
static struct {
    unsigned short port[8];
    unsigned char alignment[2];
} dma_page = {
    { 0x87, 0x83, 0x81, 0x82, 0x8f, 0x8b, 0x89, 0x8a }, { 0x65, 0x66 }
};
struct irq_vector os_irq_table[16] = {
    {8, 0}, {9, 0}, {10, 0}, {11, 0}, {12, 0}, {13, 0}, {14, 0}, {15, 0},
    {0x70, 0}, {0x71, 0}, {0x72, 0}, {0x73, 0},
    {0x74, 0}, {0x75, 0}, {0x76, 0}, {0x77, 0}
};
#define IRQ_VECTOR(n) \
    (*(struct irq_vector *)((unsigned long)os_irq_table + (unsigned)(n) * sizeof(struct irq_vector)))

static volatile struct dma_channel dma_parms[2];

/* Watcom consumes the high count byte in AL on byte channels.
 * The register constraint emits no instructions. */
unsigned char dma_byte(unsigned char);
#pragma aux dma_byte = parm nomemory [al] value [al] modify exact [];

void os_init_channel(int which, int channel)
{
    volatile struct dma_channel *p = &dma_parms[which];
    unsigned short n;

    p->channel = channel;
    n = channel & 3;
    if (channel <= 3) {
        p->mask = 0x0a;
        p->mode = 0x0b;
        p->flip_flop = 0x0c;
        p->address = n * 2;
        p->count = p->address | 1;
    } else {
        p->mask = 0xd4;
        p->mode = 0xd6;
        p->flip_flop = 0xd8;
        p->address = 0xc0 | (n << 2);
        p->count = 0xc2 | (n << 2);
    }
    p->enable = n;
    p->disable = n | 4;
    p->page = *(unsigned short *)((unsigned long)dma_page.port
                                  + (unsigned)channel * sizeof(unsigned short));
}

void os_pgm_dma(int which, unsigned long length, unsigned short mode,
                unsigned short page, unsigned short offset)
{
    volatile struct dma_channel *p = &dma_parms[which];
    unsigned char addr_high, count_high, count_low, addr_low;

    mode |= p->channel & 3;
    if (p->channel >= 4) {
        /* Word channels count pairs, rounding up an odd final byte.
         * The controller takes the transfer count minus one. */
        if (length & 1)
            length++;
        length -= 2;
        count_low = length >> 1;
        count_high = length >> 9;
        addr_low = offset >> 1;
        addr_high = offset >> 9;
        if (page & 1)
            addr_high |= 0x80;
    } else {
        count_low = length - 1;
        count_high = dma_byte((length - 1) >> 8);
        addr_low = offset;
        addr_high = offset >> 8;
    }
    save_flags();
    outp(p->mask, p->disable);
    outp(p->mode, mode);
    outp(p->flip_flop, 0);
    outp(p->address, addr_low);
    outp(p->address, addr_high);
    outp(p->page, page);
    outp(p->flip_flop, 0);
    outp(p->count, count_low);
    outp(p->count, count_high);
    outp(p->mask, p->enable);
    restore_flags();
}

void os_stop_dma(int which)
{
    volatile struct dma_channel *p = &dma_parms[which];
    outp(p->mask, p->disable);
}

unsigned long os_dma_count(int which)
{
    volatile struct dma_channel *p = &dma_parms[which];
    unsigned char lo;
    int hi;
    unsigned long count;

    save_flags();
    outp(p->flip_flop, 0);
    lo = inp(p->count);
    hi = inp(p->count);
    restore_flags();
    count = (lo + ((hi & 0xff) << 8) + 1) & 0xffff;
    if (p->channel >= 4)
        count <<= 1;
    return count;
}

/* io386 stores the count only on success. EPB also returns the unchanged
 * stack slot on error. Read its bits without evaluating an indeterminate
 * C value. The fixed frame saves ECX and ESI above the 4-byte count. */
extern unsigned read_count_slot(void);
#pragma aux read_count_slot = "mov eax,[ebp-12]" value [eax] modify exact [];

unsigned os_file_read(int handle, void *buffer, unsigned short size)
{
    unsigned count;

    gf1_status = _dos_read(handle, buffer, size, &count);
    return read_count_slot();
}

int os_file_close(int handle)
{
    int rc = _dos_close(handle);

    gf1_status = rc;
    if (gf1_status)
        rc = 16;
    return rc;
}

int os_file_seek(int handle, long offset, int origin)
{
    if (lseek(handle, offset, origin) < 0)
        return 16;
    return 0;
}

int os_file_open(const char *path)
{
    int handle;

    gf1_status = _dos_open(path, 0, &handle);
    if (!gf1_status)
        return handle;
    return -gf1_status;
}

void os_setvect(unsigned vector, gf1_isr handler)
{
    _dos_setvect(vector, handler);
}

gf1_isr os_getvect(unsigned vector)
{
    return _dos_getvect(vector);
}

void os_set_irq(int irq, gf1_isr handler)
{
    int vector;
    unsigned char mask;

    save_flags();
    vector = IRQ_VECTOR(irq).vector;
    IRQ_VECTOR(irq).previous = os_getvect(vector);
    os_setvect(vector, handler);
    mask = ~(1 << (irq & 7));
    if (irq <= 7)
        outp(0x21, (unsigned char)inp(0x21) & mask);
    else
        outp(0xa1, (unsigned char)inp(0xa1) & mask);
    restore_flags();
}

void os_unset_irq(int irq)
{
    int vector;
    unsigned char mask;

    save_flags();
    if (irq != 2) {
        mask = 1 << (irq & 7);
        if (irq <= 7)
            outp(0x21, (unsigned char)inp(0x21) | mask);
        else
            outp(0xa1, (unsigned char)inp(0xa1) | mask);
    }
    vector = IRQ_VECTOR(irq).vector;
    os_setvect(vector, IRQ_VECTOR(irq).previous);
    restore_flags();
}

void os_eoi(unsigned short irq)
{
    if (irq > 7)
        outp(0xa0, 0x20);
    outp(0x20, 0x20);
}

/* Recovered from the Gravis DIGITAL member of Deer 1.06 AUDIO_WF.LIB. */
#include "gf1drv.h"
#include "gf1abi.h"

extern unsigned char dig_init_data;
extern unsigned short gf1_freq_divisor[];
int gf1_add_voice_handler(gf1_handler);
int gf1_allocate_voice(unsigned long, void (*)(int));
void gf1_free_voice(int);
void gf1_set_addr_regs(int, unsigned long, int, int);
int gf1_dma_ready(void);
void gf1_stop_dma(void);
int gf1_dram_xfer(struct gf1_dma_buff *, unsigned long, unsigned long,
                  unsigned char, unsigned short);
unsigned inpw(unsigned);
void *memcpy(void *, const void *, unsigned);

#define BUFFER_COUNT 15
#define BUFFER_READY 1
#define BUFFER_LAST 2
#define BUFFER_BOUNDARY 4

#define VOICE_MODE 3
#define VOICE_RUNNING 1
#define VOICE_WAITING 2
#define VOICE_STARTED 4
#define DMA_ACTIVE 8
#define DMA_WAITING 0x10
#define DMA_MASK (DMA_ACTIVE | DMA_WAITING)
#define DEFER_START 2

#pragma pack(1)
struct dig_buffer {
    unsigned long address, length;
    unsigned char flags, reserved;
};

struct dig_status {
    /* Only the low byte changes during a mode or DMA transition. */
    union {
        unsigned short state;
        unsigned char state_low;
    };
    unsigned char type, command;
    unsigned char *source;
    unsigned short rate, threshold;
    unsigned long remaining, played;
    struct gf1_dma_buff *dma;
    unsigned long base, end, middle, size, used;
    unsigned short volume, playing, writing;
    unsigned long cursor, pending, separation;
    unsigned char control, ramp, update;
    short right;
    struct dig_buffer buffers[BUFFER_COUNT];
    gf1_callback callback;
};
#pragma pack()

typedef char dig_buffer_stride[sizeof(struct dig_buffer) == 10 ? 1 : -1];
typedef char dig_status_stride[sizeof(struct dig_status) == 221 ? 1 : -1];

static int dig_terminal_count(int);
static int dig_voice_handler(int);

struct dig_status dig_voice_status[32];
static unsigned short last_dma_voice;
static unsigned char stereo_dma, dma_rate;

/* These identities emit no instructions. Watcom keeps the intermediates
 * in the original registers across port I/O and the buffer updates. */
unsigned char in_al(unsigned char);
#pragma aux in_al = parm nomemory [al] value [al] modify exact [];
unsigned char in_bh(unsigned char);
#pragma aux in_bh = parm nomemory [bh] value [bh] modify exact [];
unsigned char in_bl(unsigned char);
#pragma aux in_bl = parm nomemory [bl] value [bl] modify exact [];
unsigned char in_ch(unsigned char);
#pragma aux in_ch = parm nomemory [ch] value [ch] modify exact [];
unsigned char in_cl(unsigned char);
#pragma aux in_cl = parm nomemory [cl] value [cl] modify exact [];
unsigned char in_dh(unsigned char);
#pragma aux in_dh = parm nomemory [dh] value [dh] modify exact [];
unsigned short in_ax(unsigned short);
#pragma aux in_ax = parm nomemory [ax] value [ax] modify exact [];
unsigned char *end_in_ebx(unsigned char *);
#pragma aux end_in_ebx = parm nomemory [ebx] value [ebx] modify exact [];
struct gf1_dma_buff *dma_in_eax(struct gf1_dma_buff *);
#pragma aux dma_in_eax = parm nomemory [eax] value [eax] modify exact [];
unsigned in_edx(unsigned);
#pragma aux in_edx = parm nomemory [edx] value [edx] modify exact [];
unsigned in_ebx(unsigned);
#pragma aux in_ebx = parm nomemory [ebx] value [ebx] modify exact [];
unsigned char in_ah(unsigned char);
#pragma aux in_ah = parm nomemory [ah] value [ah] modify exact [];

/* The application callbacks may change DS. */
void save_ds(void);
#pragma aux save_ds = \
    "push ds" \
    modify [];
void restore_ds(void);
#pragma aux restore_ds = \
    "pop ds" \
    modify [];

int dig_init(void)
{
    unsigned short i;
    int j;
    struct dig_status *d;

    dig_init_data = 1;
    dma_rate = 0;
    stereo_dma = 0;
    for (i = 0, d = dig_voice_status; i < gf1_voices; i++, d++) {
        d->state = 0;
        d->type = 0;
        d->command = 0;
        d->source = 0;
        d->played = 0;
        d->remaining = 0;
        d->base = 0;
        d->end = 0;
        d->used = 0;
        d->control = 3;
        d->ramp = 3;
        d->callback = 0;
        for (j = 0; j < BUFFER_COUNT; j++) {
            d->buffers[j].address = 0;
            d->buffers[j].length = 0;
            d->buffers[j].flags = 0;
        }
    }
    last_dma_voice = 0;
    if (gf1_add_dma_handler(dig_terminal_count) || gf1_add_voice_handler(dig_voice_handler))
        return 8;
    return 0;
}

static void set_addr_regs(int voice, unsigned long address, int low, int high)
{
    unsigned long delta;
    struct dig_status *d = &dig_voice_status[voice];

    gf1_set_addr_regs(voice, address, low, high);
    if (d->type & TYPE_STEREO) {
        if (d->type & TYPE_8BIT)
            delta = d->separation;
        else
            delta = d->separation >> 1;
        gf1_set_addr_regs(d->right, address + delta, low, high);
    }
}

void dig_change_voice(int voice, int enable_irq)
{
    struct dig_status *d = &dig_voice_status[voice];
    unsigned char control;

    control = d->control;
    outp(gf1_page_register, voice);
    outp(gf1_register_select, 13);
    outp(gf1_data_high, d->ramp);
    gf1_delay();
    outp(gf1_data_high, d->ramp);
    outp(gf1_register_select, 0);
    if (enable_irq) {
        outp(gf1_data_high, control | 32);
        gf1_delay();
        outp(gf1_data_high, control | 32);
    } else {
        outp(gf1_data_high, control);
        gf1_delay();
        outp(gf1_data_high, control);
    }
    if (d->type & TYPE_STEREO) {
        outp(gf1_page_register, d->right);
        outp(gf1_register_select, 13);
        outp(gf1_data_high, d->ramp);
        gf1_delay();
        outp(gf1_data_high, d->ramp);
        outp(gf1_register_select, 0);
        outp(gf1_data_high, control);
        gf1_delay();
        outp(gf1_data_high, control);
    }
}

void gf1_restart_digital(int voice)
{
    struct dig_status *d = &dig_voice_status[voice];
    unsigned long address;

    save_flags();
    gf1_enter1();
    if ((d->state & VOICE_MODE) == VOICE_WAITING) {
        address = d->buffers[d->playing].address;
        if (!(d->type & TYPE_8BIT))
            address = convert_to_16bit(address);
        set_addr_regs(voice, address, 11, 10);
    }
    d->control &= ~3;
    dig_change_voice(voice, 1);
    d->state_low = in_bh(in_bl(d->state_low & ~VOICE_MODE)) | VOICE_RUNNING;
    gf1_leave();
    restore_flags();
}

static void set_pan(unsigned short voice, unsigned short pan)
{
    save_flags();
    gf1_enter1();
    outp(gf1_page_register, voice);
    outp(gf1_register_select, 12);
    outp(gf1_data_high, pan);
    gf1_leave();
    restore_flags();
}

static void set_vol(struct dig_status *d, unsigned short voice, unsigned short volume)
{
    unsigned short current;
    unsigned masked;

    save_flags();
    gf1_enter1();
    outp(gf1_page_register, voice);
    outp(gf1_register_select, 13);
    d->ramp &= ~3;
    outp(gf1_data_high, d->ramp | 3);
    gf1_delay();
    outp(gf1_data_high, d->ramp | 3);
    outp(gf1_register_select, 0x89);
    current = (unsigned short)inpw(gf1_data_low) >> 4;
    outp(gf1_register_select, 6);
    outp(gf1_data_high, 63);
    volume &= 0xff0;
    if (volume < 0x50)
        volume = 0x50;
    if (volume > 0xfb0)
        volume = 0xfb0;
    masked = in_ax(current) & 0xff0U;
    if (masked > volume) {
        d->ramp |= 0x40;
        outp(gf1_register_select, 7);
        outp(gf1_data_high, volume >> 4);
        outp(gf1_register_select, 8);
        outp(gf1_data_high, 0xfb);
        outp(gf1_register_select, 13);
    } else if (masked < volume) {
        d->ramp &= ~0x40;
        outp(gf1_register_select, 7);
        outp(gf1_data_high, 5);
        outp(gf1_register_select, 8);
        outp(gf1_data_high, volume >> 4);
        outp(gf1_register_select, 13);
    }
    outp(gf1_data_high, d->ramp);
    gf1_delay();
    outp(gf1_data_high, d->ramp);
    do {
        outp(gf1_register_select, 0x8d);
    } while (!(inp(gf1_data_high) & 3));
    gf1_leave();
    restore_flags();
}

void gf1_dig_set_vol(unsigned short voice, unsigned short volume)
{
    struct dig_status *d = &dig_voice_status[voice];

    save_flags();
    gf1_enter1();
    if (d->state & VOICE_MODE) {
        d->volume = volume;
        set_vol(d, voice, volume);
        if (d->type & TYPE_STEREO)
            set_vol(d, d->right, volume);
    }
    gf1_leave();
    restore_flags();
}

void gf1_dig_set_pan(unsigned short voice, unsigned short pan)
{
    struct dig_status *d = &dig_voice_status[voice];

    save_flags();
    gf1_enter1();
    if ((d->state & VOICE_MODE) && !(d->type & TYPE_STEREO))
        set_pan(voice, pan);
    gf1_leave();
    restore_flags();
}

static void set_freq(int voice, unsigned long rate)
{
    struct dig_status *d = &dig_voice_status[voice];
    unsigned short frequency;

    frequency = (unsigned short)(
        ((rate << 9) + (gf1_freq_divisor[gf1_voices - 14] >> 1)) /
        gf1_freq_divisor[gf1_voices - 14]) << 1;
    save_flags();
    gf1_enter1();
    outp(gf1_page_register, voice);
    outp(gf1_register_select, 1);
    outpw(gf1_data_low, frequency);
    if (d->type & TYPE_STEREO) {
        outp(gf1_page_register, d->right);
        outp(gf1_register_select, 1);
        outpw(gf1_data_low, frequency);
    }
    gf1_leave();
    restore_flags();
}

void gf1_dig_set_freq(int index, unsigned long frequency)
{
    unsigned short voice = index, rate = frequency;
    struct dig_status *d = &dig_voice_status[voice];

    save_flags();
    gf1_enter1();
    if (d->state & VOICE_MODE) {
        d->rate = rate;
        set_freq(voice, rate);
    }
    gf1_leave();
    restore_flags();
}

void gf1_stop_digital(int voice)
{
    struct dig_status *d = &dig_voice_status[voice];

    save_flags();
    gf1_enter1();
    if (d->state & VOICE_MODE) {
        if (d->state & DMA_ACTIVE) {
            gf1_stop_dma();
            if (stereo_dma)
                stereo_dma = 0;
        }
        d->ramp = 3;
        d->control = 3;
        dig_change_voice(voice, 0);
        set_vol(d, voice, 0x50);
        if (d->type & TYPE_STEREO)
            set_vol(d, d->right, 0x50);
        if (d->callback) {
            save_ds();
            d->callback(DIG_DONE, voice, 0, 0);
            restore_ds();
        }
        d->state = 0;
        gf1_free_voice(voice);
        if (d->type & TYPE_STEREO)
            gf1_free_voice(d->right);
    }
    gf1_leave();
    restore_flags();
}

static void init_digital(int voice)
{
    struct dig_status *d = &dig_voice_status[voice];
    int i;
    unsigned long address;

    save_flags();
    gf1_enter1();
    for (i = 0; i < BUFFER_COUNT; i++) {
        d->buffers[i].address = 0;
        d->buffers[i].length = 0;
        d->buffers[i].flags = 0;
    }
    d->used = 0;
    d->writing = 0;
    d->pending = 0;
    d->cursor = d->base;
    d->playing = 0;
    if (d->type & TYPE_8BIT)
        address = d->base;
    else
        address = convert_to_16bit(d->base);
    set_addr_regs(voice, address, 11, 10);
    set_addr_regs(voice, address - 1, 3, 2);
    gf1_leave();
    restore_flags();
}

static void gf1_update_digital(int voice)
{
    struct dig_status *d = &dig_voice_status[voice];
    unsigned short i, next;
    unsigned char mode;
    unsigned long address;

    save_flags();
    gf1_enter1();
    i = d->playing;
    d->update = mode = 0;
    if (d->buffers[i].flags & BUFFER_READY) {
        for (;;) {
            next = i + 1;
            if (next == BUFFER_COUNT)
                next = 0;
            if (d->buffers[i].flags & BUFFER_BOUNDARY) {
                if (next != d->writing && (d->buffers[next].flags & BUFFER_READY)) {
                    if (d->buffers[i].address + d->buffers[i].length == d->end)
                        mode = 2;
                    else
                        mode = 1;
                }
                break;
            }
            if (next == d->writing)
                break;
            i = next;
        }
        address = d->buffers[i].address + d->buffers[i].length;
        if (!(d->type & TYPE_8BIT))
            address = convert_to_16bit(address);
        address--;
        switch (mode) {
        case 0:
            d->control &= ~8;
            d->ramp &= ~4;
            break;
        case 1:
            d->control &= ~8;
            d->ramp |= 4;
            break;
        case 2:
            d->control |= 8;
            d->ramp &= ~4;
            break;
        }
        set_addr_regs(voice, address, 5, 4);
        if ((d->state & VOICE_MODE) != 3)
            gf1_restart_digital(voice);
    }
    gf1_leave();
    restore_flags();
}

void gf1_start_digital(int voice)
{
    struct dig_status *d = &dig_voice_status[voice];

    save_flags();
    gf1_enter1();
    d->type &= ~DEFER_START;
    d->state |= VOICE_STARTED;
    set_freq(voice, d->rate);
    set_vol(d, voice, d->volume);
    if (d->type & TYPE_STEREO)
        set_vol(d, d->right, d->volume);
    if (!(d->state & DMA_ACTIVE) || !stereo_dma)
        gf1_update_digital(voice);
    gf1_leave();
    restore_flags();
}

/* Unpack one interleaved channel into the shared DMA buffer. Size
 * counts output bytes. The right pass starts one sample later. */
static void preformat(unsigned short voice, unsigned short size, int right)
{
    struct dig_status *d = &dig_voice_status[voice];
    unsigned char *dst, *src;
    unsigned char eight;
    unsigned short i;

    eight = (d->type & TYPE_8BIT) == TYPE_8BIT;
    dst = d->dma->vptr;
    src = d->source;
    if (right) {
        src++;
        if (!eight)
            src++;
    }
    if (eight) {
        for (i = size; i > 0; i--) {
            *dst++ = *src;
            src += 2;
        }
    } else {
        for (i = size >> 1; i > 0; i--) {
            *dst++ = *src++;
            *dst++ = *src;
            src += 3;
        }
    }
}

void gf1_dig_set_dma_rate(unsigned char rate)
{
    dma_rate = rate & 0x18;
}

void dig_dma_next_buffer(int voice)
{
    struct dig_status *d = &dig_voice_status[voice];
    unsigned long available, size, address, offset, half;
    unsigned char *p;
    unsigned char stereo;

    save_flags();
    gf1_enter1();
    if (gf1_dma_ready()) {
        /* Limit this transfer to the next half-buffer or wrap point.
         * Source counts include both channels, card addresses do not. */
        stereo = (d->type & TYPE_STEREO) != 0;
        size = (d->cursor < d->middle ? d->middle : d->end) - d->cursor;
        available = d->size - d->used;
        if (size > available)
            size = available;
        if (stereo)
            size <<= 1;
        if (size > d->remaining)
            size = d->remaining;
        address = d->buffers[d->writing].address = d->cursor;
        if (stereo)
            half = size >> 1;
        d->state_low = in_cl(in_bh(d->state_low & ~DMA_MASK)) | DMA_ACTIVE;
        last_dma_voice = voice;
        if (in_ch(stereo)) {
            preformat(voice, half, stereo_dma);
            offset = stereo_dma ? d->separation : 0;
            if (address + half >= d->end) {
                p = end_in_ebx((unsigned char *)d->dma->vptr + half);
                --p;
                if (in_cl(d->command) & 0x80)
                    gf1_poke(d->base + offset - 1, *p ^ 0x80);
                else
                    gf1_poke(d->base + offset - 1, *p);
                gf1_poke(d->base + offset - 2, *--p);
            }
            gf1_dram_xfer(d->dma, half, address + offset, d->command, 1);
            if (stereo_dma)
                d->buffers[d->writing].flags |= BUFFER_READY;
            stereo_dma ^= 1;
        } else {
            memcpy(d->dma->vptr, d->source, size);
            if (address + size >= d->end) {
                unsigned char command;
                p = (unsigned char *)dma_in_eax(d->dma)->vptr + size;
                --p;
                command = d->command;
                if (command & 0x80)
                    gf1_poke(d->base - 1, *p ^ 0x80);
                else
                    gf1_poke(d->base - 1, *p);
                gf1_poke(d->base - 2, *--p);
            }
            gf1_dram_xfer(d->dma, size, address, d->command, 1);
            d->buffers[d->writing].flags |= BUFFER_READY;
        }
        /* Advance the ring only after both channels have transferred. */
        if (!stereo_dma) {
            d->source += size;
            d->remaining -= size;
            d->pending += size;
            if (!d->remaining)
                d->buffers[d->writing].flags |= BUFFER_LAST;
            if (stereo)
                size = half;
            d->cursor += size;
            if ((d->end - d->cursor >= d->threshold && d->pending >= d->threshold) ||
                d->end == d->cursor) {
                if (d->cursor == d->end)
                    d->cursor = d->base;
                d->buffers[in_edx(d->writing)].flags |= BUFFER_BOUNDARY;
                d->pending = 0;
            }
            d->used += size;
            d->buffers[d->writing].length = size;
            d->writing++;
            if (d->writing == BUFFER_COUNT)
                d->writing = 0;
            if (!(d->type & DEFER_START)) {
                if (d->state & VOICE_STARTED)
                    gf1_update_digital(voice);
                else if ((d->state & VOICE_MODE) != 3)
                    gf1_start_digital(voice);
            }
        }
    } else
        d->state |= DMA_WAITING;
    gf1_leave();
    restore_flags();
}

static int dig_check_db(int voice)
{
    struct dig_status *d = &dig_voice_status[voice];
    int result;

    if (d->used < d->size && !(d->buffers[d->writing].flags & BUFFER_READY)) {
        if (d->remaining) {
            dig_dma_next_buffer(voice);
            return 1;
        }
        if (d->callback) {
            save_ds();
            result = d->callback(DIG_MORE_DATA, voice, &d->source, &d->remaining);
            restore_ds();
            if (d->state) {
                switch (result) {
                case 0:
                    if ((d->state & VOICE_MODE) == VOICE_WAITING)
                        gf1_stop_digital(voice);
                    break;
                case 1:
                    if (d->remaining)
                        dig_dma_next_buffer(voice);
                    return 1;
                case 3:
                    d->state_low = in_bl(in_dh(d->state_low & ~VOICE_MODE)) | VOICE_WAITING;
                    return 1;
                }
            }
        }
    }
    return 0;
}

static int dig_terminal_count(int channel)
{
    struct dig_status *d;
    unsigned short first, i;

    if (gf1_dma_ready()) {
        /* Finish a stereo pair before polling the other voices in order. */
        first = last_dma_voice;
        if (stereo_dma) {
            dig_check_db(first);
            return 1;
        }
        d = &dig_voice_status[first];
        d->state &= ~DMA_MASK;
        if (++first == gf1_voices)
            first = 0;
        for (i = first, d = &dig_voice_status[in_ebx(first)]; i < gf1_voices; i++, d++)
            if ((d->state & VOICE_MODE) && dig_check_db(i))
                return 1;
        for (i = 0, d = dig_voice_status; i < first; i++, d++)
            if ((d->state & VOICE_MODE) && dig_check_db(i))
                return 1;
    }
    return 0;
}

static int dig_voice_handler(int voice)
{
    struct dig_status *d = &dig_voice_status[voice];
    unsigned char flags, state;
    unsigned short i, last, next;
    unsigned char active;
    unsigned long size;

    state = d->state & VOICE_MODE;
    if (!state)
        goto stopped;
    i = d->playing;
    last = d->writing;
    do {
        next = i + 1;
        if (next == BUFFER_COUNT)
            next = 0;
        flags = d->buffers[i].flags;
        size = d->buffers[i].length;
        d->used -= size;
        if (d->type & TYPE_STEREO)
            size <<= 1;
        d->played += size;
        d->buffers[i].flags = 0;
        i = d->playing = next;
        if ((flags & BUFFER_LAST) && d->callback) {
            save_ds();
            d->callback(2, voice, 0, 0);
            restore_ds();
            if (!d->state)
                goto stopped;
        }
    } while (!(flags & BUFFER_BOUNDARY) && next != last);
    active = (flags & BUFFER_BOUNDARY) && next != last && (d->buffers[i].flags & BUFFER_READY);
    d->update = 1;
    if (!active) {
        d->state_low = in_al(in_ch(d->state_low & ~VOICE_MODE)) | VOICE_WAITING;
        d->control = in_ah(d->control) | 3;
        dig_change_voice(voice, 0);
    }
    if ((d->state & DMA_MASK) || dig_check_db(voice) || active) {
        if (d->update)
            gf1_update_digital(voice);
handled:
        return 1;
    }
    if (state != VOICE_RUNNING)
        goto handled;
    gf1_stop_digital(voice);
stopped:
    return 0;
}

int gf1_play_next_buffer(int voice, unsigned char *source, unsigned long size)
{
    struct dig_status *d = &dig_voice_status[voice];

    save_flags();
    gf1_enter1();
    if (d->remaining == 0) {
        d->remaining = size;
        d->source = source;
        if (d->used < d->size && !(d->buffers[d->writing].flags & BUFFER_READY))
            dig_dma_next_buffer(voice);
        gf1_leave();
        restore_flags();
        return 0;
    }
    gf1_leave();
    restore_flags();
    return 1;
}

int gf1_play_digital(int priority, unsigned char *source, unsigned long size, unsigned long base,
                     unsigned short volume, unsigned short pan, unsigned short rate,
                     unsigned char type, struct gf1_dma_buff *dma, gf1_callback callback)
{
    struct dig_status *d;
    unsigned short command;
    int voice;
    struct block block;

    save_flags();
    gf1_enter1();
    command = 0;
    voice = gf1_allocate_voice((unsigned short)priority, gf1_stop_digital);
    if (voice == NO_MORE_VOICES) {
        gf1_leave();
        restore_flags();
        return voice;
    }
    d = &dig_voice_status[voice];
    if (type & TYPE_STEREO) {
        d->right = gf1_allocate_voice((unsigned short)priority, gf1_stop_digital);
        if (d->right == NO_MORE_VOICES) {
            gf1_free_voice(voice);
            gf1_leave();
            restore_flags();
            return d->right;
        }
    }

    d->state = VOICE_WAITING;
    d->remaining = 0;
    d->source = 0;
    d->type = type;
    if (type & TYPE_INVERT_MSB)
        command |= 0x80;
    d->command = command;
    d->played = 0;
    /* Allow a block header and 32 bytes of wrap space. Stereo uses
     * a second region with the same separation before its first sample. */
    gf1_read_block(base - 32, &block);
    d->base = base;
    d->size = block.size - 64;
    if (type & TYPE_STEREO) {
        d->size >>= 1;
        d->separation = d->size + 32;
    }
    d->middle = base + (d->size >> 1);
    d->end = base + d->size;
    d->volume = volume;
    d->ramp = 3;
    if (type & TYPE_8BIT)
        d->control = 0;
    else
        d->control = 4;
    d->callback = callback;
    d->rate = rate;
    d->threshold = rate / 128;
    if (d->type & TYPE_STEREO)
        d->threshold <<= 1;
    if (!(d->type & TYPE_8BIT))
        d->threshold <<= 1;
    init_digital(voice);
    set_freq(voice, d->rate);
    d->dma = dma;
    if (d->type & TYPE_STEREO) {
        set_pan(voice, 0);
        set_pan(d->right, 15);
    } else
        set_pan(voice, pan);
    if (size)
        gf1_play_next_buffer(voice, source, size);
    gf1_leave();
    restore_flags();
    return voice;
}

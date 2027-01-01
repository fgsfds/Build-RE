/* Adapted from Deer-RE's DIGITAL member. See LICENSES/README.md. */
#include "voiceirq.h"
#include "gfvoice.h"

#define NO_MORE_VOICES (-1)
#define VOICE_WAITING 2
#define TYPE_8BIT 1
#define TYPE_INVERT_MSB 4
#define TYPE_STEREO 8

#pragma pack(1)
struct block {
    unsigned long size;
    unsigned long next, prev;
    unsigned short reserved;
    unsigned char flags;
};
#pragma pack()
typedef char gf1_block_size[sizeof(struct block) == 15 ? 1 : -1];

extern int lot7p_allocate_voice(unsigned long, void (*)(int));
extern void lot7p_stop_voice(int);
extern void lot7p_release_voice(unsigned);
extern void lot7p_voice_read_block(unsigned, unsigned char *);
extern void lot7p_reset_voice_buffers(int);
extern int lot7p_queue_voice_data(int, unsigned char *, unsigned long);

int lot7p_play_digital(int priority, unsigned char *source, unsigned long size, unsigned long base,
                     unsigned short volume, unsigned short pan, unsigned short rate,
                     unsigned char type, struct dma_buffer *dma, gf1_callback callback)
{
    struct gf1_voice *d;
    unsigned short command;
    int voice;
    struct block block;

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    command = 0;
    voice = lot7p_allocate_voice((unsigned short)priority, lot7p_stop_voice);
    if (voice == NO_MORE_VOICES) {
        lot7p_leave_voice_critical();
        lot7p_irq_restore();
        return voice;
    }
    d = &lot7p_voice_records[voice];
    if (type & TYPE_STEREO) {
        d->partner.parts.index = lot7p_allocate_voice((unsigned short)priority, lot7p_stop_voice);
        if ((short)d->partner.parts.index == NO_MORE_VOICES) {
            lot7p_release_voice(voice);
            lot7p_leave_voice_critical();
            lot7p_irq_restore();
            return (short)d->partner.parts.index;
        }
    }

    d->state = VOICE_WAITING;
    d->source_bytes = 0;
    d->source = 0;
    d->flags = type;
    if (type & TYPE_INVERT_MSB)
        command |= 0x80;
    d->mode = command;
    d->played = 0;
    /* Allow a block header and 32 bytes of wrap space. Stereo uses
     * a second region with the same separation before its first sample. */
    lot7p_voice_read_block(base - 32, (unsigned char *)&block);
    d->base = base;
    d->capacity = block.size - 64;
    if (type & TYPE_STEREO) {
        d->capacity >>= 1;
        d->channel_bytes = d->capacity + 32;
    }
    d->middle = base + (d->capacity >> 1);
    d->limit = base + d->capacity;
    d->volume = volume;
    d->partner.parts.ramp = 3;
    if (type & TYPE_8BIT)
        d->control = 0;
    else
        d->control = 4;
    d->callback = callback;
    d->frequency = rate;
    d->threshold = rate / 128;
    if (d->flags & TYPE_STEREO)
        d->threshold <<= 1;
    if (!(d->flags & TYPE_8BIT))
        d->threshold <<= 1;
    lot7p_reset_voice_buffers(voice);
    lot7p_update_frequency(voice, d->frequency);
    d->staging = dma;
    if (d->flags & TYPE_STEREO) {
        lot7p_gf1_set_pan(voice, 0);
        lot7p_gf1_set_pan((short)d->partner.parts.index, 15);
    } else
        lot7p_gf1_set_pan(voice, pan);
    if (size)
        lot7p_queue_voice_data(voice, source, size);
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
    return voice;
}

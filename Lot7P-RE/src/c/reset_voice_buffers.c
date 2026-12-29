#include "voiceirq.h"
#include "gfvoice.h"

extern unsigned long lot7p_voice_support_35a80(unsigned long);

/* Keep both loop variables live across the three stores per slot. */
extern int buffer_slot(int);
#pragma aux buffer_slot = parm [edi] value [edi] modify exact []
extern struct gf1_voice *current_record(struct gf1_voice *);
#pragma aux current_record = parm [edx] value [edx] modify exact []

void lot7p_reset_voice_buffers(int voice)
{
    struct gf1_voice *v = &lot7p_voice_records[voice];
    unsigned long address;
    int i = buffer_slot(0);

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    do {
        i = buffer_slot(i);
        v = current_record(v);
        v->buffers[i].address = 0;
        v->buffers[i].length = 0;
        v->buffers[i].flags = 0;
    } while (++i < 15);
    v->buffered = 0;
    v->next = 0;
    v->remaining = 0;
    v->cursor = v->base;
    v->current = 0;

    /* Playback begins at the base. The loop end precedes the first
       sample, in bytes for 8-bit data and GF1 word addresses otherwise. */
    if (v->flags & 1)
        address = v->base;
    else
        address = lot7p_voice_support_35a80(v->base);
    lot7p_write_voice_addresses(voice, address, 11, 10);
    lot7p_write_voice_addresses(voice, address - 1, 3, 2);
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
}

/* Retain the original function alignment. */
void lot7p_reset_voice_buffers_end(void) {}

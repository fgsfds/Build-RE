#include "voiceirq.h"
#include "gfvoice.h"

extern void lot7p_transfer_voice_buffer(int);

/* The application retains the block until the driver consumes it.
   Reject a second block even if there is room in the card's ring. */
int lot7p_queue_voice_data(int voice, unsigned char *data, unsigned long size)
{
    struct gf1_voice *v = &lot7p_voice_records[voice];

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    if (!v->source_bytes) {
        v->source_bytes = size;
        v->source = data;
        if (v->buffered < v->capacity && !(v->buffers[v->next].flags & 1))
            lot7p_transfer_voice_buffer(voice);
        lot7p_leave_voice_critical();
        lot7p_irq_restore();
        return 0;
    }
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
    return 1;
}

/* Retain the original function alignment. */
void lot7p_queue_voice_data_end(void) {}

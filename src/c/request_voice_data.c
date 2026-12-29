#include "gfvoice.h"

extern void lot7p_transfer_voice_buffer(int);
extern void lot7p_stop_voice(int);

/* Preserve DS across the application callback. Keep its result out of
   EAX until DS has been restored. */
void save_ds(void);
#pragma aux save_ds = "push ds" modify exact [edx]
void restore_ds(void);
#pragma aux restore_ds = "pop ds" modify exact [eax]

extern unsigned char state_flags(unsigned char);
#pragma aux state_flags = parm [dh] value [dh] modify exact []
extern unsigned char paused_flags(unsigned char);
#pragma aux paused_flags = parm [bl] value [bl] modify exact []

int lot7p_request_voice_data(int voice)
{
    struct gf1_voice *v = &lot7p_voice_records[voice];
    int result;

    if (v->buffered >= v->capacity || (v->buffers[v->next].flags & 1))
        return 0;
    if (v->source_bytes) {
        lot7p_transfer_voice_buffer(voice);
        return 1;
    }
    if (!v->callback)
        return 0;
    save_ds();
    result = v->callback(GF1_MORE_DATA, voice, &v->source, &v->source_bytes);
    restore_ds();
    if (!v->state)
        return 0;
    switch (result) {
    case GF1_DONE:
        if ((v->state & 3) == 2)
            lot7p_stop_voice(voice);
        break;
    case GF1_MORE_DATA:
        if (v->source_bytes)
            lot7p_transfer_voice_buffer(voice);
        return 1;
    case GF1_PAUSE:
        *(unsigned char *)&v->state = paused_flags(state_flags(v->state & ~3)) | 2;
        return 1;
    }
    return 0;
}

/* Retain the original function alignment. */
void lot7p_request_voice_data_end(void) {}

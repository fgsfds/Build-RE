#include "gfvoice.h"

extern unsigned char lot7p_voice_runtime_flag_0;
extern unsigned short lot7p_dma_voice, lot7p_voice_count;
extern int lot7p_voice_is_idle(void);
extern int lot7p_request_voice_data(int);

/* The callback preserves the start of the scan in DX across refills. */
extern struct gf1_voice *active_record(struct gf1_voice *);
#pragma aux active_record = parm [ecx] value [ecx] modify exact []
extern unsigned short completed_voice(unsigned short);
#pragma aux completed_voice = parm [ax] value [ax] modify exact []
extern unsigned char right_channel(unsigned char);
#pragma aux right_channel = parm [dl] value [dl] modify exact []
extern unsigned short scan_start(unsigned short);
#pragma aux scan_start = parm [dx] value [dx] modify exact []

int lot7p_voice_timer_callback(void)
{
    unsigned short first, voice, completed;
    unsigned char right;
    struct gf1_voice *v;

    if (!lot7p_voice_is_idle())
        goto idle;
    right = right_channel(lot7p_voice_runtime_flag_0);
    completed = completed_voice(lot7p_dma_voice);
    if (right) {
        /* Finish the second half of this stereo pair before advancing. */
        lot7p_request_voice_data(completed_voice(completed));
        return 1;
    }
    v = &lot7p_voice_records[completed];
    v = active_record(v);
    v->state &= ~0x18;
    first = completed + 1;
    first = scan_start(first);
    if (first == lot7p_voice_count)
        first = 0;

    /* Visit each active voice at most once, wrapping at the card limit. */
    v = &lot7p_voice_records[first];
    for (voice = first; voice < lot7p_voice_count; ++voice, ++v) {
        first = scan_start(first);
        if ((v->state & 3) && lot7p_request_voice_data(voice))
            return 1;
    }
    v = lot7p_voice_records;
    for (voice = 0; voice < first; ++voice, ++v) {
        first = scan_start(first);
        if ((v->state & 3) && lot7p_request_voice_data(voice))
            return 1;
    }
idle:
    return 0;
}

/* Retain the original function alignment. */
void lot7p_voice_timer_callback_end(void) {}

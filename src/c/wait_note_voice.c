/* Adapted from Deer-RE GF1NOTE. See LICENSES/README.md. */
#include "voiceirq.h"
#include "voiceio.h"
#include "gf1note.h"

#define ENTER() do { lot7p_irq_off(); lot7p_increment_voice_critical_depth(); } while (0)
#define LEAVE() do { lot7p_leave_voice_critical(); lot7p_irq_restore(); } while (0)
#define SELECT(r) lot7p_write_port_byte(lot7p_voice_select_port, (r))
#define WRITE(r, x) do { SELECT(r); lot7p_write_port_byte(lot7p_voice_data_port, (x)); } while (0)
/* GF1 control changes require a second data write after the delay. */
#define LATCH(r, x) do { WRITE(r, x); lot7p_voice_io_delay(); lot7p_write_port_byte(lot7p_voice_data_port, (x)); } while (0)

extern void lot7p_release_voice(unsigned);
#pragma aux lot7p_release_voice parm [eax] modify exact [eax]
extern void lot7p_music_operation_320a8(void);

unsigned in_eax(unsigned);
#pragma aux in_eax = parm nomemory [eax] value [eax] modify exact []
unsigned in_ebx(unsigned);
#pragma aux in_ebx = parm nomemory [ebx] value [ebx] modify exact []
unsigned in_ecx(unsigned);
#pragma aux in_ecx = parm nomemory [ecx] value [ecx] modify exact []

/* Nine words per channel. Preserve the scaled word index in EBX. */
#define CHANNEL(ch) ((struct channel *)((unsigned char *)&lot7p_note_channels + \
                     2 * in_ebx(in_ecx(ch) * (sizeof(struct channel) / 2))))

void lot7p_wait_note_voice(int voice)
{
    struct note_voice *v;
    unsigned index, offset;

    ENTER();
    index = in_eax(voice);
    /* Keep the 32 + 1 byte stride split across ECX and EAX. */
    offset = in_ecx(index) * (sizeof(*v) - 1) + index;
    v = (struct note_voice *)((unsigned char *)&lot7p_note_voices + in_ecx(offset));
    if (v->flags & ACTIVE) {
        lot7p_write_port_byte(lot7p_voice_page_port, voice);
        /* Wait for the GF1 volume ramp to stop before releasing the voice. */
        do {
            SELECT(0x8d);
        } while (!(lot7p_read_port_byte(lot7p_voice_data_port) & 3));
        LATCH(0, 3);
        v->flags = 0;
        v->resume_step = 0;
        lot7p_release_voice(voice);
        lot7p_note_status[voice].flags = 0;
        lot7p_note_status[voice].key = 0;
        if ((v->wave->vibrato_depth || CHANNEL(v->channel)->vibrato_depth) &&
            !--lot7p_vibrato_voice_count)
            lot7p_music_operation_320a8();
    }
    LEAVE();
}

/* Supply the alignment before the next procedure. */
void lot7p_wait_note_voice_end(void) {}

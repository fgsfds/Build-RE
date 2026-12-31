/* Adapted from Deer-RE GF1NOTE. See LICENSES/README.md. */
#include "voiceio.h"
#include "gf1note.h"

#define SELECT(r) lot7p_write_port_byte(lot7p_voice_select_port, (r))
#define WRITE(r, x) do { SELECT(r); lot7p_write_port_byte(lot7p_voice_data_port, (x)); } while (0)
/* GF1 control changes require a second data write after the delay. */
#define LATCH(r, x) do { WRITE(r, x); lot7p_voice_io_delay(); lot7p_write_port_byte(lot7p_voice_data_port, (x)); } while (0)

#define WRITE_WORD(r, x) do { SELECT(r); lot7p_write_port_word(lot7p_voice_address_port, (x)); } while (0)

extern unsigned lot7p_read_port_word(unsigned);

/* Register constraints only. The high bytes hold the next control
   and flags while the low bytes still hold the cleared values. */
unsigned char in_cl(unsigned char);
#pragma aux in_cl = parm nomemory [cl] value [cl] modify exact nomemory []
unsigned char in_al(unsigned char);
#pragma aux in_al = parm nomemory [al] value [al] modify exact nomemory []
unsigned char in_ch(unsigned char);
#pragma aux in_ch = parm nomemory [ch] value [ch] modify exact nomemory []
unsigned char in_ah(unsigned char);
#pragma aux in_ah = parm nomemory [ah] value [ah] modify exact nomemory []
unsigned char in_dl(unsigned char);
#pragma aux in_dl = parm nomemory [dl] value [dl] modify exact nomemory []
unsigned in_ecx(unsigned);
#pragma aux in_ecx = parm nomemory [ecx] value [ecx] modify exact nomemory []

unsigned char control_with_flags(unsigned char, unsigned char);
#pragma aux control_with_flags = parm nomemory [ah] [ch] value [ah] modify exact nomemory []
unsigned in_eax(unsigned);
#pragma aux in_eax = parm nomemory [eax] value [eax] modify exact nomemory []

/* The note initializer installs this callback on the volume interrupt.
   The return value reports whether an active voice consumed the event. */
int lot7p_note_volume_handler(int voice)
{
    struct note_voice *v = &lot7p_note_voices[voice];
    unsigned char restart, current, state;
    unsigned short target, level;
    int stage;

    if (v->flags & ACTIVE) {
        v->ramp &= 0x5f;
        lot7p_write_port_byte(lot7p_voice_page_port, voice);
        LATCH(13, 3);
        SELECT(0x89);
        current = (unsigned short)lot7p_read_port_word(lot7p_voice_address_port) >> 8;
        if (v->resume_step) {
            v->envelope_step = v->resume_step - 1;
            v->resume_step = 0;
            restart = in_al(1);
        } else {
            v->envelope_step = in_dl(v->envelope_step + 1);
            restart = 0;
        }
        stage = v->envelope_step;
        if (stage >= 6) {
            if (!restart)
                v->previous_level = v->target_level;
            {
                unsigned char ctl = in_al(v->control) & 0xd7;
                unsigned char flags = in_cl(v->flags) & 0xf1;
                unsigned char next_control, saved_flags;

                v->control = ctl;
                next_control = ctl | 32;
                v->flags = flags;
                saved_flags = in_cl(flags);
                v->control = control_with_flags(in_ah(next_control), saved_flags);
                v->flags = in_ch(saved_flags) | 12;
            }
            /* Restore the loop boundary selected by the sample mode. */
            if (v->wave->modes & 16) {
                WRITE_WORD(3, v->wave->start_low);
                WRITE_WORD(2, v->wave->start_high);
            } else {
                WRITE_WORD(5, v->wave->end_low);
                WRITE_WORD(4, v->wave->end_high);
            }
            LATCH(0, v->control);
        } else if (stage == 3 && (v->wave->modes & 32) && !((state = in_al(v->flags)) & 4)) {
            v->flags = in_ah(state) | 2;
            if (!in_dl(restart))
                v->previous_level = v->target_level;
            v->sustain_level = v->wave->envelope_offset[2];
            if (v->wave->tremolo_depth || lot7p_note_channels[v->channel].tremolo_depth) {
                SELECT(0x89);
                level = (unsigned short)lot7p_read_port_word(lot7p_voice_address_port) >> 4;
                if ((int)level > v->tremolo_low)
                    v->ramp |= 64;
                else
                    v->ramp &= ~64;
                WRITE(6, v->tremolo_rate);
                WRITE(7, v->tremolo_low);
                WRITE(8, v->tremolo_high);
                v->ramp |= 0x18;
            }
        } else {

            v->ramp = in_dl(v->ramp) | 32;
            WRITE(6, v->wave->envelope_rate[stage]);
            if (restart)
                target = v->target_level;
            else {
                v->previous_level = v->target_level;
                target = v->wave->envelope_offset[in_ecx(stage)] * in_eax(v->volume) / 255U;
                if (target < 5)
                    target = 5;
                v->target_level = target;
            }
            if ((unsigned short)current >= target) {
                v->ramp |= 64;
                SELECT(7);
            } else {
                v->ramp &= ~64;
                SELECT(8);
            }
            lot7p_write_port_byte(lot7p_voice_data_port, in_cl(target));
        }
        LATCH(13, v->ramp);
        return 1;
    }
    return 0;
}

void lot7p_note_volume_handler_end(void) {}

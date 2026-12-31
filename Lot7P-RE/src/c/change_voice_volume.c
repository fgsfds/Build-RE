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

extern unsigned lot7p_read_port_word(unsigned);

/* These empty register declarations emit no instructions. Keep EDI live
   across the level comparison, and the last-stage wave pointer in EDX. */
unsigned begin_level_comparison(void);
#pragma aux begin_level_comparison = value [edi] modify exact [eax edx]
void end_level_comparison(unsigned);
#pragma aux end_level_comparison = parm [edi] modify exact []

struct wave_struct *final_wave(struct wave_struct *);
#pragma aux final_wave = parm nomemory [edx] value [edx] modify exact nomemory []

void lot7p_change_voice_volume(int voice, int volume)
{
    struct note_voice *v;
    struct channel *ch;
    unsigned target, current, previous, next;
    int stage, level;
    volatile unsigned short synth;

    ENTER();
    v = &lot7p_note_voices[voice];
    ch = &lot7p_note_channels[v->channel];
    synth = ch->synth;
    /* Velocity and the caller's channel volume are 7-bit indices.
       Both volume curves use a pair of 255-based factors. */
    if (lot7p_gf1_linear_volumes)
        level = lot7p_gf1_synth_volume[synth] * lot7p_gf1_volume_table[v->velocity]
              * lot7p_gf1_volume_table[volume];
    else
        level = lot7p_gf1_synth_volume[synth] * (v->velocity + 128) * (volume + 128);
    v->volume = level / 65025;
    if (v->wave->tremolo_depth || ch->tremolo_depth)
        lot7p_calculate_tremolo(voice, v->channel);

    lot7p_write_port_byte(lot7p_voice_page_port, voice);
    v->ramp &= 0x47;
    LATCH(13, 3);
    SELECT(0x89);
    current = (int)lot7p_read_port_word(lot7p_voice_address_port) >> 4;
    stage = v->envelope_step;
    /* Preserve the fraction of the ramp already played, in 1024ths.
       A resumed envelope carries its position over from the last update. */
    if (!v->resume_step) {
        if (v->target_level == v->previous_level ||
            (stage == 3 && (v->wave->modes & 32) && (v->flags & 2))) {
            v->ramp_position = 1024;
        } else {
            v->ramp_position = ((int)current - (v->previous_level << 4)) * 1024 /
                               ((v->target_level - v->previous_level) * 16);
            if (v->ramp_position < 0)
                v->ramp_position *= -1;
            else if (v->ramp_position == 0)
                v->ramp_position = 1024;
        }
        if (v->ramp_position > 1024)
            v->ramp_position = 1024;
    }

    /* A held note uses the sustain level on both sides of step three. */
    if (stage == 0) {
        next = v->wave->envelope_offset[0] * v->volume / 255U;
        previous = 0;
    } else if (stage >= 6) {
        previous = next = v->volume * final_wave(v->wave)->envelope_offset[5] / 255U;
    } else if (stage == 3 && (v->wave->modes & 32)) {
        if (v->flags & 2) {
            next = previous = v->sustain_level * v->volume / 255U;
        } else {
            next = v->volume * v->wave->envelope_offset[stage] / 255U;
            previous = v->volume * v->sustain_level / 255U;
        }
    } else {
        next = v->volume * v->wave->envelope_offset[stage] / 255U;
        previous = v->wave->envelope_offset[stage - 1] * v->volume / 255U;
    }
    if (next < 5)
        next = 5;
    if (previous < 5)
        previous = 5;

    /* Watcom rounds the signed interpolation toward zero after adding 512. */
    {
        int position = v->ramp_position;
        int delta = (int)next - (int)previous;
        delta *= position;
        position = delta + 512;
        delta = position;
        target = previous + delta / 1024;
    }
    if (target > 251)
        target = 251;
    else if (target < 5)
        target = 5;

    /* Register 7 holds the lower endpoint, 8 the upper. During release
       the current level can fall, but must never rise. */
    current >>= 4;
    level = begin_level_comparison();
    if (target < current) {
        v->ramp |= 0x40;
        WRITE(7, (unsigned char)target);
        WRITE(8, (unsigned char)current);
    } else if (target > current) {
        end_level_comparison(level);
        if (stage > 3)
            target = current;
        else {
            v->ramp &= ~0x40;
            WRITE(7, (unsigned char)current);
            WRITE(8, (unsigned char)target);
        }
    }
    if (target != current) {
        v->previous_level = previous;
        v->target_level = next;
        WRITE(6, 0x43);
    }
    v->resume_step = v->envelope_step + 1;
    v->ramp |= 0x20;
    LATCH(13, v->ramp);
    LEAVE();
}

/* Retain Watcom alignment in the preceding function. */
void lot7p_voice_volume_end(void) {}

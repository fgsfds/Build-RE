/* Gravis GF1NOTE, recovered from the Deer 1.06 sound library. */
#include "gf1abi.h"
#include "gf1drv.h"

#define ENTER() do { save_flags(); gf1_enter1(); } while (0)
#define LEAVE() do { gf1_leave(); restore_flags(); } while (0)
#define SELECT(r) outp(gf1_register_select, (r))
#define WRITE(r, x) do { SELECT(r); outp(gf1_data_high, (x)); } while (0)
#define WRITE_WORD(r, x) do { SELECT(r); outpw(gf1_data_low, (x)); } while (0)
/* GF1 control and ramp writes need a second strobe after the delay. */
#define LATCH(r, x) do { WRITE(r, x); gf1_delay(); outp(gf1_data_high, (x)); } while (0)

#define ACTIVE 1
#define NVOICE 32
#define NCHANNEL 32
#define LAYERS 4

unsigned inpw(unsigned);
int gf1_enable_timer2(gf1_timer_handler, int);
void gf1_disable_timer2(void);
int gf1_add_voice_handler(gf1_handler);
int gf1_add_volume_handler(gf1_handler);
void gf1_free_voice(int);
void gf1_adjust_priority(int, int);
extern unsigned char gf1_note_init_data, vol_table[];
extern long gf1_scale_table[];

#pragma pack(1)
struct note_voice {
    struct wave_struct *wave;
    int ramp_position;
    unsigned short base_fc, fc;
    short vibrato;
    unsigned char tremolo_low, tremolo_high, tremolo_rate;
    unsigned short volume;
    unsigned char flags, control, ramp, resume_step;
    unsigned char step, sweep, phase, period;  /* Vibrato timer */
    unsigned char envelope_step, velocity, channel;
    unsigned char sustain_level, target_level, previous_level;
};

struct note {
    unsigned char flags, key, channel, reserved;
};

struct channel {
    unsigned char flags, volume;
    unsigned short bend, synth;
    struct patch *patch;
    unsigned char balance;
    unsigned char vibrato_depth, vibrato_rate, vibrato_sweep;
    unsigned char tremolo_depth, tremolo_rate, tremolo_sweep;
    unsigned char reserved;
};
#pragma pack()

typedef char voice_record_size[sizeof(struct note_voice) == 33 ? 1 : -1];
typedef char note_record_size[sizeof(struct note) == 4 ? 1 : -1];
typedef char channel_record_size[sizeof(struct channel) == 18 ? 1 : -1];

struct note_voice voice_status[NVOICE];
short other_voices[NVOICE][LAYERS];
struct note note_status[NVOICE];
struct channel channel_status[NCHANNEL];
short gf1_m_volume[2];
short vibrato_voice_count;

unsigned long gf1_log_table[12] = {
    1024, 1085, 1149, 1218, 1290, 1367, 1448, 1534, 1625, 1722, 1825, 1933
};
unsigned char gf1_linear_volumes = 1;

static int note_voice_handler(int);
static int note_volume_handler(int);
static void change_voice_volume(int, int);
static void calculate_vibrato(int, int, int);
static void calculate_tremolo(int, int);
static void enable_vibrato(void);
static void disable_vibrato(void);
static int do_note_vibrato(void);
static long calculate_scaled_frequency(struct wave_struct *, int);

/* Empty register constraints keep the original Watcom operand choices. */
unsigned in_eax(unsigned);
#pragma aux in_eax = parm nomemory [eax] value [eax] modify exact [];
unsigned in_ebx(unsigned);
#pragma aux in_ebx = parm nomemory [ebx] value [ebx] modify exact [];
unsigned in_ecx(unsigned);
#pragma aux in_ecx = parm nomemory [ecx] value [ecx] modify exact [];
unsigned in_edx(unsigned);
#pragma aux in_edx = parm nomemory [edx] value [edx] modify exact [];
unsigned in_edi(unsigned);
#pragma aux in_edi = parm nomemory [edi] value [edi] modify exact [];
unsigned char in_al(unsigned char);
#pragma aux in_al = parm nomemory [al] value [al] modify exact [];
unsigned char in_ah(unsigned char);
#pragma aux in_ah = parm nomemory [ah] value [ah] modify exact [];
unsigned char in_cl(unsigned char);
#pragma aux in_cl = parm nomemory [cl] value [cl] modify exact [];
unsigned char in_ch(unsigned char);
#pragma aux in_ch = parm nomemory [ch] value [ch] modify exact [];
unsigned char in_dl(unsigned char);
#pragma aux in_dl = parm nomemory [dl] value [dl] modify exact [];
unsigned char in_dh(unsigned char);
#pragma aux in_dh = parm nomemory [dh] value [dh] modify exact [];
struct channel *channel_for_tremolo(struct channel *);
#pragma aux channel_for_tremolo = parm nomemory [eax] value [eax] modify exact [];
struct wave_struct *rate_wave(struct wave_struct *);
#pragma aux rate_wave = parm nomemory [edx] value [edx] modify exact [];
struct wave_struct *volume_wave(struct wave_struct *);
#pragma aux volume_wave = parm nomemory [eax] value [eax] modify exact [];

int gf1_note_init(void)
{
    int i;
    struct note_voice *v;
    struct channel *ch;

    gf1_note_init_data = 1;
    gf1_linear_volumes = 1;
    for (i = 0, v = voice_status; i < NVOICE; ++i, ++v) {
        v->ramp = 64;
        v->velocity = 127;
        v->volume = 255;
        v->period = 1;
        v->flags = 0;
        v->control = 0;
        v->resume_step = 0;
    }
    for (i = 0, ch = channel_status; i < NCHANNEL; ++i, ++ch) {
        ch->volume = 100;
        ch->bend = 1024;
        ch->balance = 16;
        ch->flags = 0;
        ch->patch = 0;
        ch->vibrato_depth = 0;
        ch->vibrato_rate = 0;
        ch->vibrato_sweep = 0;
        ch->tremolo_depth = 0;
        ch->tremolo_rate = 0;
        ch->tremolo_sweep = 0;
        ch->synth = i >> 4;
    }
    vibrato_voice_count = 0;
    for (i = 0; i < 2; ++i)
        gf1_m_volume[i] = 255;
    if (gf1_add_volume_handler(note_volume_handler))
        return 8;
    if (gf1_add_voice_handler(note_voice_handler))
        return 8;
    return 0;
}

/* Save the fractional ramp position in units of 1/1024. The next
 * volume interrupt resumes the interrupted envelope step. */
static void change_voice_volume(int voice, int volume)
{
    struct note_voice *v;
    struct channel *ch;
    unsigned target, current, previous, next;
    int stage, level;
    unsigned short synth;

    ENTER();
    v = &voice_status[voice];
    ch = &channel_status[v->channel];
    synth = ch->synth;
    if (gf1_linear_volumes)
        level = gf1_m_volume[synth] * vol_table[v->velocity] * vol_table[volume];
    else
        level = gf1_m_volume[synth] * (v->velocity + 128) * (volume + 128);
    v->volume = level / 65025;
    if (v->wave->tremolo_depth || ch->tremolo_depth)
        calculate_tremolo(voice, v->channel);

    outp(gf1_page_register, voice);
    v->ramp &= 0x47;
    LATCH(13, 3);
    SELECT(0x89);
    current = (int)inpw(gf1_data_low) >> 4;
    stage = v->envelope_step;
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
    if (stage == 0) {
        next = v->volume * v->wave->envelope_offset[0] / 255U;
        previous = 0;
    } else if (stage >= 6) {
        previous = next = v->volume * v->wave->envelope_offset[5] / 255U;
    } else if (stage == 3 && (v->wave->modes & 32)) {
        if (v->flags & 2) {
            next = previous = v->sustain_level * v->volume / 255U;
        } else {
            next = v->volume * v->wave->envelope_offset[stage] / 255U;
            previous = v->volume * v->sustain_level / 255U;
        }
    } else {
        next = v->volume * v->wave->envelope_offset[stage] / 255U;
        previous = v->volume * v->wave->envelope_offset[stage - 1] / 255U;
    }
    if (next < 5)
        next = 5;
    if (previous < 5)
        previous = 5;
    target = previous + (((int)next - (int)previous) * v->ramp_position + 512) / 1024;
    if (target > 251)
        target = 251;
    else if (target < 5)
        target = 5;
    current >>= 4;
    if (target < current) {
        v->ramp |= 0x40;
        WRITE(7, (unsigned char)target);
        WRITE(8, (unsigned char)current);
    } else if (target > current) {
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

void gf1_midi_change_volume(int channel, int volume)
{
    unsigned i;
    struct note_voice *v;

    if ((unsigned)volume < 1)
        volume = 1;
    else if ((unsigned)volume > 127)
        volume = 127;
    ENTER();
    channel_status[channel].volume = volume;
    for (i = 0, v = voice_status; i < gf1_voices; ++i, ++v) {
        if ((v->flags & ACTIVE) && v->channel == (unsigned char)channel)
            change_voice_volume(i, volume);
    }
    LEAVE();
}

void gf1_channel_pitch_bend(int channel, int ratio)
{
    unsigned i;
    struct note_voice *v;

    ENTER();
    for (i = 0, v = voice_status; i < gf1_voices; ++i, ++v) {
        if ((v->flags & ACTIVE) && v->channel == (unsigned char)channel) {
            v->fc = (v->base_fc * ratio) >> 10;
            if (v->wave->vibrato_depth || channel_status[channel].vibrato_depth)
                calculate_vibrato(i, 1, channel);
            outp(gf1_page_register, i);
            WRITE_WORD(1, v->fc << 1);
        }
    }
    channel_status[channel].bend = ratio;
    LEAVE();
}

void gf1_midi_synth_volume(int synth, int volume)
{
    unsigned i;
    struct note_voice *v;
    struct channel *ch;

    if (volume < 0)
        volume = 0;
    else if (volume > 127)
        volume = 127;
    if (gf1_linear_volumes) {
        volume = vol_table[volume];
        gf1_m_volume[(unsigned short)synth] = volume;
    } else {
        gf1_m_volume[(unsigned short)synth] = volume << 1;
    }
    ENTER();
    for (i = 0, v = voice_status; i < gf1_voices; ++i, ++v) {
        if (v->flags & ACTIVE) {
            ch = &channel_status[v->channel];
            if (ch->synth == (unsigned short)synth)
                change_voice_volume(i, ch->volume);
        }
    }
    LEAVE();
}

/* Turning the vibrato off leaves the caller's low EBX byte in the rate.
 * The depth then selects the instrument settings. */
unsigned entry_rate(void);
#pragma aux entry_rate = value [ebx] modify exact nomemory [];

void gf1_midi_set_vibrato(int channel, int amount)
{
    struct channel *ch;
    struct note_voice *v;
    int depth, old_depth, rate = entry_rate();
    int was_on, now_on;
    unsigned i;

    if (!amount)
        depth = 0;
    else {
        depth = (amount * 30) / 128 + 2;
        rate = 200;
    }
    ENTER();
    ch = &channel_status[in_edx(channel)];
    old_depth = ch->vibrato_depth;
    ch->vibrato_sweep = 0;
    ch->vibrato_rate = rate;
    ch->vibrato_depth = depth;
    for (i = 0, v = voice_status; i < gf1_voices; ++i, ++v) {
        if ((v->flags & ACTIVE) && v->channel == (unsigned char)channel) {
            was_on = old_depth || v->wave->vibrato_depth;
            now_on = depth || v->wave->vibrato_depth;
            if ((was_on != 0) ^ in_edx(now_on != 0)) {
                if (in_eax(now_on) && ++vibrato_voice_count == 1)
                    enable_vibrato();
                else if (!now_on && --vibrato_voice_count == 0)
                    disable_vibrato();
            }
            if (v->wave->vibrato_depth || ch->vibrato_depth)
                calculate_vibrato(i, !depth, channel);
        }
    }
    LEAVE();
}

static int do_note_vibrato(void)
{
    struct note_voice *v;
    unsigned i;
    int delta;

    for (i = 0, v = voice_status; i < gf1_voices; ++i, ++v) {
        if ((v->flags & ACTIVE) &&
            (v->wave->vibrato_depth || channel_status[v->channel].vibrato_depth)) {
            delta = (v->vibrato * (unsigned)v->step) / v->period;
            switch (v->phase) {
            case 0: break;
            case 1: delta = v->vibrato - delta; break;
            case 2: delta = -delta; break;
            case 3: delta = (v->vibrato - delta) * -1; break;
            }
            if (v->sweep && v->wave->vibrato_sweep) {
                delta = ((v->wave->vibrato_sweep - v->sweep--) * delta) /
                        v->wave->vibrato_sweep;
            }
            outp(gf1_page_register, i);
            WRITE_WORD(1, (v->fc + delta) << 1);
            if (++v->step >= v->period) {
                v->step = 0;
                v->phase = (v->phase + 1) % 4;
            }
        }
    }
    return 0;
}

static void enable_vibrato(void)
{
    gf1_enable_timer2(do_note_vibrato, 187);
}

static void disable_vibrato(void)
{
    gf1_disable_timer2();
}

static void calculate_vibrato(int voice, int reset, int channel)
{
    struct note_voice *v;
    unsigned sweep;
    struct channel *ch;
    struct wave_struct *wave;
    unsigned depth, rate;
    unsigned frequency;
    unsigned note, next, index, next_index, octave, next_octave;
    unsigned long low, high, ratio;
    unsigned fraction;
    unsigned divisor;

    v = &voice_status[voice];
    ch = &channel_status[channel];
    wave = v->wave;
    depth = ch->vibrato_depth;
    if (depth) {
        rate = ch->vibrato_rate;
        sweep = ch->vibrato_sweep;
    } else {
        depth = wave->vibrato_depth;
        rate = wave->vibrato_rate;
        sweep = wave->vibrato_sweep;
    }
    frequency = (in_edx(rate) * 2334 + 5000) / 100;
    divisor = frequency * 4;
    v->period = 45289 / divisor;
    v->period += (unsigned char)(((45289 % divisor) > frequency * 2) ? 1 : 0);
    if (!v->period)
        v->period = 1;
    /* The table covers one octave. Interpolate 21 steps per semitone. */
    note = depth / 21;
    index = note % 12;
    next = note + 1;
    next_index = next % 12;
    octave = note / 12;
    next_octave = next / 12;
    low = gf1_log_table[index] << octave;
    high = in_edi(gf1_log_table[next_index] << next_octave);
    fraction = depth % 21;
    ratio = low + (fraction * (high - low)) / 21;
    v->vibrato = (((ratio * in_eax(v->fc)) >> 10) - v->fc) >> 1;
    if (reset) {
        v->step = 0;
        v->phase = 0;
        v->sweep = sweep;
    }
}

/* Pick the ramp range and the smallest timer scale that covers it. */
static void calculate_tremolo(int voice, int channel)
{
    struct note_voice *v = &voice_status[voice];
    struct channel *ch = channel_for_tremolo(&channel_status[in_ebx(channel)]);
    unsigned depth, rate, center, span, time;
    int width;
    unsigned range;
    int half, scale;

    depth = ch->tremolo_depth;
    if (depth) {
        rate = ch->tremolo_rate;
    } else {
        depth = v->wave->tremolo_depth;
        rate = v->wave->tremolo_rate;
    }
    center = (unsigned)v->wave->envelope_offset[2] * in_ecx(v->volume) / 255;
    range = (depth + 1) >> 3;
    half = (int)range >> 1;
    if (center - half < 5)
        center = 5 + half;
    if (center + half + (range & 1) > 251)
        center = 251 - half - (range & 1);
    v->tremolo_low = center - half;
    v->tremolo_high = center + half + (range & 1);
    width = in_ebx((v->tremolo_high - in_eax(v->tremolo_low)) << 4);
    span = (in_ecx(gf1_voices) << 4) * width;
    time = 5000000 / (rate * 2334 + 5000);
    time *= 100000;
    scale = 0;
    if (span <= time) {
        do {
            ++scale;
            span <<= 3;
        } while (scale <= 3 && span <= time);
    }
    if (scale > 3)
        scale = 3;
    v->tremolo_rate = (span + (time >> 1)) / time;
    if (v->tremolo_rate > 63)
        v->tremolo_rate = 63;
    v->tremolo_rate |= scale << 6;
}

unsigned long gf1_calc_fc(unsigned long rate, long root, unsigned long frequency)
{
    ENTER();
    frequency = ((frequency << 9) + (root >> 1)) / root;
    frequency = ((frequency << 9) + (rate >> 1)) / rate;
    LEAVE();
    return frequency;
}

static long calculate_scaled_frequency(struct wave_struct *wave, int note)
{
    long low, high;
    int fraction;

    note -= wave->scale_frequency;
    note *= wave->scale_factor;
    fraction = note & 1023;
    note = (note >> 10) + wave->scale_frequency;
    if (note < 0)
        note = 0;
    if (note >= 128)
        return gf1_scale_table[127];
    low = gf1_scale_table[note];
    high = gf1_scale_table[note + 1];
    if (note >= 95) {
        low >>= 5;
        low += ((high - low) * fraction) >> 10;
        return low << 5;
    }
    return low + (((high - low) * fraction) >> 10);
}

void gf1_midi_stop_voice(int voice)
{
    struct note_voice *v;

    ENTER();
    v = &voice_status[voice];
    if (v->flags & ACTIVE) {
        v->flags &= 0xf1;
        v->flags |= 12;
        outp(gf1_page_register, voice);
        LATCH(13, 3);
        SELECT(0x89);
        if ((inpw(gf1_data_low) >> 8) > 5) {
            v->ramp = 64;
            WRITE(7, 5);
            WRITE(6, 63);
            LATCH(13, v->ramp);
        }
    }
    LEAVE();
}

short gf1_midi_status_voice(int voice)
{
    struct note_voice *v = &voice_status[voice];

    ENTER();
    if (v->flags & ACTIVE) {
        outp(gf1_page_register, voice);
        SELECT(0x8d);
        if (!(inp(gf1_data_high) & 3)) {
            LEAVE();
            return 1;
        }
        SELECT(0x80);
        if (!(inp(gf1_data_high) & 3)) {
            LEAVE();
            return 1;
        }
    }
    LEAVE();
    return 0;
}

short gf1_midi_status_note(int voice)
{
    int i;

    ENTER();
    for (i = 0; i < LAYERS; ++i) {
        /* The driver follows each entry as the next row, even after -1.
         * Compute the flat address to preserve that behavior. */
        voice = *(short *)((unsigned long)other_voices
                           + (unsigned)voice * sizeof(other_voices[0])
                           + (unsigned)i * sizeof(short));
        if (voice != -1 && gf1_midi_status_voice(i))
            break;
    }
    LEAVE();
    return i != LAYERS;
}

void gf1_midi_wait_voice(int voice)
{
    struct note_voice *v;

    ENTER();
    v = &voice_status[voice];
    if (v->flags & ACTIVE) {
        outp(gf1_page_register, voice);
        do {
            SELECT(0x8d);
        } while (!(inp(gf1_data_high) & 3));
        LATCH(0, 3);
        v->flags = 0;
        v->resume_step = 0;
        gf1_free_voice(voice);
        note_status[voice].flags = 0;
        note_status[voice].key = 0;
        if (v->wave->vibrato_depth || channel_status[v->channel].vibrato_depth)
            if (!--vibrato_voice_count)
                disable_vibrato();
    }
    LEAVE();
}

void gf1_midi_stop_note(int voice)
{
    int i, n;

    ENTER();
    for (i = 0; i < LAYERS; ++i) {
        n = other_voices[voice][i];
        if (n != -1)
            gf1_midi_stop_voice(n);
    }
    for (i = 0; i < LAYERS; ++i) {
        n = other_voices[voice][i];
        if (n != -1 && (voice_status[n].flags & ACTIVE))
            gf1_midi_wait_voice(n);
    }
    LEAVE();
}

/* Note-on uses AX for the unbent frequency and EAX for the detune check. */
int gf1_allocate_voice(unsigned long, void (*)(int));
unsigned short in_ax(unsigned short);
#pragma aux in_ax = parm nomemory [ax] value [ax] modify exact [];
struct patch *volume_patch(struct patch *);
#pragma aux volume_patch = parm nomemory [eax] value [eax] modify exact [];

/* The GF1 data port takes a dword argument. Clear the accumulator
 * before loading its low byte on little-endian x86. The channel path
 * reuses the detune accumulator after the frequency is final. */
#define EXTEND_BYTE(acc, x) ((acc) = 0, *(unsigned char *)&(acc) = (x), (acc))

void gf1_midi_note_on(struct patch *patch, int priority, int key,
                      int velocity, int channel)
{
    int layers, layer, count;
    int voices[LAYERS];
    int m;
    int i;
    unsigned long wave_data;
    short sibling;
    struct channel *ch;
    struct wave_struct *wave, *next;
    long frequency;
    unsigned long adjusted;
    struct note_voice *v;
    int shift;
    unsigned volume;

    if (!velocity) {
        gf1_midi_note_off(key, channel);
        return;
    }
    ch = &channel_status[channel];
    if (!patch)
        patch = ch->patch;
    if (!patch)
        return;

    ENTER();
    layers = patch->nlayers;
    voices[0] = -1;
    for (layer = 0; layer < layers; ++layer) {
        int voice;
        voices[layer] = -1;
        wave = patch->layer[layer];
        if (wave->scale_factor != 1024)
            frequency = calculate_scaled_frequency(wave, key);
        else
            frequency = gf1_scale_table[key];
        if (volume_patch(patch)->detune != 1024) {
            /* Reduce the product before applying the 10-bit detune factor. */
            shift = 0;
            if (frequency >= 0x80000) {
                frequency >>= 4;
                ++shift;
                if (frequency >= 0x80000) {
                    frequency >>= 4;
                    ++shift;
                }
            }
            adjusted = (unsigned long)frequency * in_edx(patch->detune) + 512;
            frequency = adjusted >> 10;
            if (shift) {
                frequency = (unsigned long)frequency << 4;
                --shift;
            }
            if (shift)
                frequency = (unsigned long)frequency << 4;
        }
        /* Prefer the following waveform when two note ranges overlap. */
        count = patch->waves[layer];
        for (i = 0; i < count; ++i) {
            next = wave + 1;
            if (frequency <= (long)in_edi(wave->high_note)
                    && frequency >= wave->low_note) {
                if (i >= count - 1)
                    break;
                if (frequency > next->high_note || frequency < next->low_note)
                    break;
            }
            wave = next;
        }
        if (i == count)
            continue;
        voice = gf1_allocate_voice(priority, gf1_midi_stop_note);
        if (voice == -1)
            continue;
        voices[layer] = voice;
        note_status[voice].key = in_dl(key);
        note_status[voice].channel = in_dl(channel);
        note_status[voice].flags = 0;
        v = &voice_status[voice];
        v->channel = in_al(channel);
        if (velocity < 1)
            velocity = 1;
        else if (velocity > 127)
            velocity = 127;
        v->velocity = velocity;
        if (gf1_linear_volumes)
            v->volume = (gf1_m_volume[ch->synth] * vol_table[velocity]
                         * vol_table[ch->volume]) / 65025;
        else
            v->volume = ((int)in_eax(gf1_m_volume[ch->synth])
                         * (velocity + 128) * (ch->volume + 128)) / 65025;
        v->wave = wave;
        v->base_fc = gf1_calc_fc(wave->rate, wave->root_note, frequency);
        if (ch->bend == 1024)
            v->fc = in_ax(v->base_fc);
        else {
            unsigned long bend = (unsigned long)v->base_fc * ch->bend;
            v->fc = bend >> 10;
        }
        outp(gf1_page_register, voice);
        WRITE_WORD(1, v->fc << 1);
        SELECT(12);
        if (ch->balance != 16)
            outp(gf1_data_high, EXTEND_BYTE(adjusted, ch->balance));
        else
            outp(gf1_data_high, EXTEND_BYTE(wave_data, wave->balance));
        v->control = 0;
        v->ramp = 0;
        if (wave->modes & 4)
            v->control |= 8;
        if (wave->modes & 1)
            v->control |= 4;
        if (wave->modes & 8)
            v->control |= 16;
        if (wave->modes & 16) {
            v->control |= 64;
            WRITE_WORD(11, wave->end_low);
            WRITE_WORD(10, wave->end_high);
        } else {
            WRITE_WORD(11, wave->start_low);
            WRITE_WORD(10, wave->start_high);
        }
        WRITE_WORD(3, wave->loop_start_low);
        WRITE_WORD(2, wave->loop_start_high);
        WRITE_WORD(5, wave->loop_end_low);
        WRITE_WORD(4, wave->loop_end_high);
        v->envelope_step = 0;
        WRITE(6, EXTEND_BYTE(wave_data, wave->envelope_rate[0]));
        WRITE(7, 5);
        SELECT(8);
        volume = wave->envelope_offset[0] * v->volume / 255U;
        if (volume < 5)
            volume = 5;
        v->sustain_level = 0;
        v->previous_level = 0;
        v->target_level = volume;
        outp(gf1_data_high, volume);
        v->ramp |= 32;
        if (wave->vibrato_depth || ch->vibrato_depth) {
            calculate_vibrato(voice, 1, channel);
            if (++vibrato_voice_count == 1)
                enable_vibrato();
        }
        if (wave->tremolo_depth || ch->tremolo_depth)
            calculate_tremolo(in_edi(voice), channel);
        v->flags = ACTIVE;
        v->resume_step = 0;
        LATCH(13, v->ramp);
        LATCH(0, v->control);
    }
    /* Every allocated voice carries the complete list, including itself.
       Layers with no matching wave or no free voice keep the -1 sentinel. */
    for (layer = 0; layer < layers; ++layer) {
        if (voices[layer] != -1) {
            for (m = 0; m < layers; ++m) {
                sibling = voices[m];
                other_voices[voices[layer]][m] = sibling;
            }
            for (; m < LAYERS; ++m) {
                sibling = -1;
                other_voices[voices[layer]][m] = sibling;
            }
        }
    }
    LEAVE();
}

#undef EXTEND_BYTE

void gf1_midi_note_off(int key, int channel)
{
    int i, layer, voice;
    struct note_voice *v;
    unsigned char modes;

    ENTER();
    /* A held pedal defers key release for every matching layer. */
    if (channel_status[channel].flags & 1) {
        for (i = 0; i < NVOICE; ++i)
            if (note_status[i].key == (unsigned char)key &&
                note_status[i].channel == (unsigned char)channel)
                note_status[i].flags |= 1;
        LEAVE();
        return;
    }
    {
        for (i = 0; i < NVOICE; ++i)
            if (note_status[i].key == (unsigned char)key &&
                note_status[i].channel == (unsigned char)channel)
                break;
        if (i != NVOICE) {
            for (layer = 0; layer < LAYERS; ++layer) {
                voice = other_voices[i][layer];
                if (voice == -1)
                    continue;
                v = &voice_status[voice];
                gf1_adjust_priority(voice, 32);
                if (!(v->flags & ACTIVE) || (v->flags & 4))
                    continue;
                note_status[voice].flags &= ~1;
                note_status[voice].key = 0;
                v->flags = in_ah(in_al(v->flags & 0xf9)) | 4;
                if (!(v->wave->modes & 0x40)) {
                    outp(gf1_page_register, voice);
                    v->control = in_al(in_dh(v->control & 0xd7)) | 32;
                    if (v->wave->modes & 16) {
                        WRITE_WORD(3, v->wave->start_low);
                        WRITE_WORD(2, v->wave->start_high);
                    } else {
                        WRITE_WORD(5, v->wave->end_low);
                        WRITE_WORD(4, v->wave->end_high);
                    }
                    LATCH(0, v->control);
                }
                modes = in_dh(volume_wave(v->wave)->modes);
                if (!(modes & 0x40) || (modes & 0x80)) {
                    unsigned short current;
                    LATCH(13, 3);
                    v->envelope_step = 5;
                    v->ramp = in_cl(in_cl(v->ramp) | 0x60);
                    v->ramp = in_ch(v->ramp) & ~0x18;
                    SELECT(0x89);
                    current = (unsigned short)inpw(gf1_data_low) >> 8;
                    if (!v->sustain_level && v->volume)
                        v->sustain_level = current * 255U / v->volume;
                    v->target_level = 5;
                    v->previous_level = current;
                    WRITE(6, v->wave->envelope_rate[5]);
                    WRITE(7, 5);
                    LATCH(13, v->ramp);
                } else if (modes & 32) {
                    unsigned target;
                    unsigned short current;
                    outp(gf1_page_register, voice);
                    LATCH(13, 3);
                    if (v->envelope_step < 3)
                        v->envelope_step = 3;
                    v->ramp = in_al(in_ch(v->ramp | 32)) & ~0x18;
                    WRITE(6, v->wave->envelope_rate[3]);
                    SELECT(0x89);
                    current = inpw(gf1_data_low);
                    current >>= 8;
                    if (!in_ah(v->sustain_level) && v->volume)
                        v->sustain_level = current * 255U / v->volume;
                    v->previous_level = current;
                    target = volume_wave(v->wave)->envelope_offset[3] * in_eax(v->volume) / in_edi(255U);
                    if (target < 5)
                        target = 5;
                    if ((unsigned char)current < target) {
                        v->ramp = in_dh(v->ramp) & ~64;
                        WRITE(7, current);
                        WRITE(8, v->target_level = target);
                    } else {
                        v->ramp = in_dl(v->ramp) | 64;
                        WRITE(7, v->target_level = target);
                        WRITE(8, current);
                    }
                    LATCH(13, v->ramp);
                }
            }
        }
    }
    LEAVE();
}

void gf1_midi_channel_sustain(int channel, int sustain)
{
    unsigned i;

    ENTER();
    if (sustain) {
        channel_status[channel].flags |= 1;
    } else {
        channel_status[channel].flags &= ~1;
        for (i = 0; i < gf1_voices; ++i) {
            if (note_status[i].channel == (unsigned char)channel &&
                (note_status[i].flags & 1) && note_status[i].key)
                gf1_midi_note_off(note_status[i].key, note_status[i].channel);
        }
    }
    LEAVE();
}

static int note_voice_handler(int voice)
{
    struct note_voice *v = &voice_status[voice];

    if (v->flags & ACTIVE) {
        v->control &= 0x5f;
        outp(gf1_page_register, voice);
        LATCH(0, v->control);
        if ((v->flags & 8) && v->envelope_step) {
            gf1_midi_stop_voice(voice);
            gf1_midi_wait_voice(voice);
        }
        return 1;
    }
    return 0;
}

static int note_volume_handler(int voice)
{
    struct note_voice *v = &voice_status[voice];
    unsigned char restart, current;
    unsigned short target, level;
    int stage;

    if (v->flags & ACTIVE) {
        v->ramp &= 0x5f;
        outp(gf1_page_register, voice);
        LATCH(13, 3);
        SELECT(0x89);
        current = (unsigned short)inpw(gf1_data_low) >> 8;
        if (v->resume_step) {
            v->envelope_step = v->resume_step - 1;
            v->resume_step = 0;
            restart = 1;
        } else {
            v->envelope_step++;
            restart = 0;
        }
        stage = v->envelope_step;
        if (stage >= 6) {
            if (!restart)
                v->previous_level = v->target_level;
            v->flags = in_cl(in_dh(v->flags & 0xf1)) | 12;
            v->control = in_al(in_ch(v->control & 0xd7)) | 32;
            if (v->wave->modes & 16) {
                WRITE_WORD(3, v->wave->start_low);
                WRITE_WORD(2, v->wave->start_high);
            } else {
                WRITE_WORD(5, v->wave->end_low);
                WRITE_WORD(4, v->wave->end_high);
            }
            LATCH(0, v->control);
        } else if (stage == 3 && (v->wave->modes & 32) && !(v->flags & 4)) {
            v->flags = in_ah(v->flags) | 2;
            if (!in_dl(restart))
                v->previous_level = v->target_level;
            v->sustain_level = v->wave->envelope_offset[2];
            if (v->wave->tremolo_depth || channel_status[v->channel].tremolo_depth) {
                SELECT(0x89);
                level = (unsigned short)inpw(gf1_data_low) >> 4;
                if ((int)in_edx(level) > v->tremolo_low)
                    v->ramp |= 64;
                else
                    v->ramp &= ~64;
                WRITE(6, v->tremolo_rate);
                WRITE(7, v->tremolo_low);
                WRITE(8, v->tremolo_high);
                v->ramp |= 0x18;
            }
        } else {
            stage = in_ecx(stage);
            v->ramp |= 32;
            WRITE(6, rate_wave(v->wave)->envelope_rate[stage]);
            if (restart)
                target = v->target_level;
            else {
                v->previous_level = v->target_level;
                target = v->wave->envelope_offset[stage] * v->volume / 255U;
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
            outp(gf1_data_high, in_cl(target));
        }
        LATCH(13, v->ramp);
        return 1;
    }
    return 0;
}

int layer_count(int);
#pragma aux layer_count = parm nomemory [eax] value [eax] modify exact [];

void gf1_midi_silence_patch_notes(struct patch *patch)
{
    int l, count, n;
    unsigned i;
    struct note_voice *v;
    struct wave_struct *wave;
    int m;
    struct note_voice *next;

    ENTER();
    for (i = 0, v = voice_status; i < gf1_voices; ++i, ++v) {
        if (v->flags & ACTIVE) {
            count = layer_count(patch->nlayers);
            for (l = 0; l < count; ++l) {
                n = patch->waves[l];
                wave = patch->layer[l];
                while (n && wave != v->wave) {
                    wave++;
                    n--;
                }
                if (n)
                    break;
            }
            if (l != count)
                gf1_midi_stop_voice(i);
        }
    }
    for (i = 0, next = voice_status; i < gf1_voices; ++i, ++next) {
        if (next->flags & ACTIVE) {
            count = layer_count(patch->nlayers);
            for (l = 0; l < count; ++l) {
                m = patch->waves[l];
                wave = patch->layer[l];
                while (m && wave != next->wave) {
                    wave++;
                    m--;
                }
                if (m)
                    break;
            }
            if (l != count)
                gf1_midi_wait_voice(i);
        }
    }
    LEAVE();
}

void gf1_midi_patch_removed(struct patch *patch)
{
    int i;
    struct channel *ch;

    for (i = 0, ch = channel_status; i < NCHANNEL; ++i, ++ch)
        if (ch->patch == patch)
            ch->patch = 0;
}

void gf1_midi_change_program(struct patch *patch, int channel)
{
    channel_status[channel].patch = patch;
}

void gf1_midi_set_balance(int balance, int channel)
{
    unsigned i;
    struct note_voice *v;
    /* The controller reset path passes -1 for the channel. Preserve
     * the driver's flat address calculation even in that case. */
    unsigned offset = (unsigned)channel * sizeof(struct channel);

    if (balance == -1) {
        ((struct channel *)((unsigned long)channel_status + offset))->balance = 16;
    } else {
        balance >>= 3;
        ((struct channel *)((unsigned long)channel_status + offset))->balance = balance;
        ENTER();
        for (i = 0, v = voice_status; i < gf1_voices; ++i, ++v) {
            if ((v->flags & ACTIVE) && v->channel == (unsigned char)channel) {
                outp(gf1_page_register, i);
                WRITE(12, balance);
            }
        }
        LEAVE();
    }
}

void gf1_midi_all_sounds_off(int channel)
{
    unsigned i;
    struct note_voice *v;

    ENTER();
    for (i = 0, v = voice_status; i < gf1_voices; ++i, ++v) {
        if ((v->flags & ACTIVE) && v->channel == (unsigned char)channel)
            gf1_midi_stop_voice(i);
    }
    for (i = 0, v = voice_status; i < gf1_voices; ++i, ++v) {
        if ((v->flags & ACTIVE) && v->channel == (unsigned char)channel)
            gf1_midi_wait_voice(i);
    }
    LEAVE();
}

void gf1_midi_all_notes_off(int channel)
{
    int i;

    ENTER();
    for (i = 0; i < NVOICE; ++i) {
        if (note_status[i].key && note_status[i].channel == (unsigned char)channel)
            gf1_midi_note_off(note_status[i].key, channel);
    }
    LEAVE();
}

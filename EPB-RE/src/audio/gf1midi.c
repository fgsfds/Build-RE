#include "gf1abi.h"

#define CHANNELS(x) { x, x, x, x, x, x, x, x, x, x, x, x, x, x, x, x }

/* Per-channel pitch bend sensitivity and registered parameter number. */
int pbs_msb[16] = CHANNELS(2);
unsigned pbs_lsb[16] = CHANNELS(0);
int rpn_msb[16] = CHANNELS(0);
int rpn_lsb[16] = CHANNELS(0);
int channel_volume[16] = CHANNELS(100);
int channel_expression[16] = CHANNELS(127);
int channel_pan[16] = CHANNELS(16);

extern unsigned long gf1_log_table[12];
void gf1_channel_pitch_bend(int, int);
void gf1_midi_set_vibrato(int, int);
void gf1_midi_change_volume(int, int);
void gf1_midi_set_balance(int, int);
void gf1_midi_channel_sustain(int, int);
void gf1_midi_all_notes_off(int);

/* Interpolate adjacent semitone ratios. Unity is 1024 in the GF1 driver.
 * The driver accepts 16 channels and 7-bit data. Coarse sensitivity is
 * initially 2 and capped at 24 semitones, so the two octave shifts are
 * at most two bits. The fine sensitivity counter wraps independently.
 * For a downward bend use the reciprocal of the interpolated value. */
void gf1_midi_pitch_bend(int channel, int lsb, int msb)
{
    int amount, fraction, ratio;
    unsigned note, next, index, next_index, octave, next_octave;
    unsigned long low, high;
    unsigned char down = 0;

    if (pbs_msb[channel]) {
        amount = (lsb + (msb << 7) - 8192) * pbs_msb[channel];
        if (amount < 0) {
            down = 1;
            amount = -amount;
        }
        note = amount >> 13;
        fraction = amount % 8192;
        index = note % 12;
        next = note + 1;
        next_index = next % 12;
        octave = note / 12;
        next_octave = next / 12;
        low = gf1_log_table[index] << octave;
        high = gf1_log_table[next_index] << next_octave;
        ratio = ((fraction * (high - low)) >> 13) + low;
        if (down)
            ratio = 1024 * 1024 / ratio;
    } else
        ratio = 1024;
    gf1_channel_pitch_bend(channel, ratio);
}

void gf1_midi_parameter(int channel, int number, int value)
{
    switch (number) {
    case 1:
        gf1_midi_set_vibrato(channel, value);
        break;
    case 6:
        if (!rpn_msb[channel] && !rpn_lsb[channel]) {
            if (value > 24)
                value = 24;
            pbs_msb[channel] = value;
        }
        break;
    case 38:
        if (!rpn_msb[channel] && !rpn_lsb[channel])
            pbs_lsb[channel] = value;
        break;
    case 96:
        if (!rpn_msb[channel] && !rpn_lsb[channel])
            pbs_lsb[channel] += value;
        break;
    case 97:
        if (!rpn_msb[channel] && !rpn_lsb[channel])
            pbs_lsb[channel] -= value;
        break;
    case 7:
        channel_volume[channel] = value;
        gf1_midi_change_volume(channel, value * channel_expression[channel] / 127);
        break;
    case 10:
        gf1_midi_set_balance(value, channel);
        break;
    case 11:
        channel_expression[channel] = value;
        gf1_midi_change_volume(channel, value * channel_volume[channel] / 127);
        break;
    /* Fine volume and expression leave the coarse values unchanged. */
    case 39:
        break;
    case 43:
        break;
    case 64:
        gf1_midi_channel_sustain(channel, value >= 64);
        break;
    case 100:
        rpn_lsb[channel] = value;
        break;
    case 101:
        rpn_msb[channel] = value;
        break;
    case 121:
        gf1_midi_channel_sustain(channel, 0);
        gf1_midi_set_vibrato(channel, 0);
        gf1_channel_pitch_bend(channel, 1024);
        channel_volume[channel] = 100;
        channel_expression[channel] = 127;
        gf1_midi_change_volume(channel, 100);
        /* The original reset call reverses the usual balance arguments. */
        gf1_midi_set_balance(channel, -1);
        break;
    case 120:
    case 123:
    case 124:
    case 125:
    case 126:
    case 127:
        gf1_midi_all_notes_off(channel);
        break;
    }
}

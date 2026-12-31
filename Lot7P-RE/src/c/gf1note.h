#ifndef LOT7P_GF1_NOTE_H
#define LOT7P_GF1_NOTE_H

/* Packed GF1NOTE driver records adapted from Deer-RE's GF1NOTE and GF1ABI.
   These are independent of the larger PCM voice records in gfvoice.h.
   See LICENSES/README.md. */
#define ACTIVE 1
#define NVOICE 32
#define NCHANNEL 32
#define LAYERS 4

#pragma pack(1)
struct wave_struct {
    unsigned long loop_start, loop_end;
    long low_note, high_note, root_note;
    unsigned long address;
    unsigned short scale_frequency, sample_rate, scale_factor;
    unsigned short start_low, start_high, loop_start_low, loop_start_high;
    unsigned short loop_end_low, loop_end_high, end_low, end_high, rate;
    unsigned long size;
    unsigned char fractions, balance;
    unsigned char envelope_rate[6], envelope_offset[6];
    unsigned char tremolo_sweep, tremolo_rate, tremolo_depth;
    unsigned char vibrato_sweep, vibrato_rate, vibrato_depth, modes;
};
typedef char wave_record_size[sizeof(struct wave_struct) == 73 ? 1 : -1];

struct patch {
    short nlayers;
    struct wave_struct *layer[LAYERS];
    short waves[LAYERS];
    unsigned short detune;
};
typedef char patch_record_size[sizeof(struct patch) == 28 ? 1 : -1];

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

extern struct note_voice lot7p_note_voices[NVOICE];
extern short lot7p_layer_voices[NVOICE][LAYERS];
extern struct note lot7p_note_status[NVOICE];
extern struct channel lot7p_note_channels[NCHANNEL];
extern short lot7p_gf1_synth_volume[2];
extern short lot7p_vibrato_voice_count;
extern unsigned char lot7p_gf1_note_init_data, lot7p_gf1_linear_volumes;
extern unsigned char lot7p_gf1_volume_table[];
/* Entry 128 aliases the MIDI service nesting counter. */
extern volatile long lot7p_gf1_scale_table[129];
extern volatile unsigned short lot7p_voice_count;

extern void lot7p_voice_io_delay(void);
extern int lot7p_note_voice_handler(int);
extern int lot7p_note_volume_handler(int);
extern int lot7p_do_note_vibrato(void);
extern void lot7p_change_voice_volume(int, int);
extern void lot7p_calculate_tremolo(int, int);
extern void lot7p_calculate_vibrato(int, int, int);
extern short lot7p_note_voice_active(int);
extern void lot7p_stop_note_voice(int);
extern void lot7p_wait_note_voice(int);

#endif

/* Packed live records shared with GF1NOTE. See SOURCE.md. */
#ifndef EPB_GF1_NOTES_H
#define EPB_GF1_NOTES_H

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

#pragma pack()

typedef char voice_record_size[sizeof(struct note_voice) == 33 ? 1 : -1];
typedef char note_record_size[sizeof(struct note) == 4 ? 1 : -1];

extern struct note_voice voice_status[32];
extern struct note note_status[32];

#endif

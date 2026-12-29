#ifndef EPB_SNDSTATE_H
#define EPB_SNDSTATE_H
#pragma pack(1)
typedef struct {
    unsigned char *data;
    unsigned char lock;
    int size;
    int count;
} SampleState;
typedef struct {
    short owner;
    int handle;
} PlayingVoice;
#pragma pack()

typedef char SampleSizeCheck[sizeof(SampleState) == 13 ? 1 : -1];
typedef char VoiceSizeCheck[sizeof(PlayingVoice) == 6 ? 1 : -1];
#define NUM_SOUNDS 450
#define MAX_ACTIVE 4
extern SampleState sample_state[NUM_SOUNDS];
extern PlayingVoice sample_voices[NUM_SOUNDS][MAX_ACTIVE];

extern int play_sprite_sound(unsigned short sound, short owner);

#endif

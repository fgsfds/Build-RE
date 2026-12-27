/* GF1 digital playback and pause share 32 packed 221-byte records. */
#ifndef EPB_GF1_PLAY_H
#define EPB_GF1_PLAY_H

#include "gf1abi.h"

#define BUFFER_COUNT 15
#define BUFFER_READY 1
#define BUFFER_LAST 2
#define BUFFER_BOUNDARY 4

#define VOICE_MODE 3
#define VOICE_RUNNING 1
#define VOICE_WAITING 2
#define VOICE_STARTED 4
#define DMA_ACTIVE 8
#define DMA_WAITING 0x10
#define DMA_MASK (DMA_ACTIVE | DMA_WAITING)
#define DEFER_START 2

#pragma pack(1)
struct dig_buffer {
    unsigned long address, length;
    unsigned char flags, reserved;
};

struct dig_status {
    /* Only the low byte changes during a mode or DMA transition. */
    union {
        unsigned short state;
        unsigned char state_low;
    };
    unsigned char type, command;
    unsigned char *source;
    unsigned short rate, threshold;
    unsigned long remaining, played;
    struct gf1_dma_buff *dma;
    unsigned long base, end, middle, size, used;
    unsigned short volume, playing, writing;
    unsigned long cursor, pending, separation;
    unsigned char control, ramp, update;
    short right;
    struct dig_buffer buffers[BUFFER_COUNT];
    gf1_callback callback;
};
#pragma pack()

typedef char dig_buffer_stride[sizeof(struct dig_buffer) == 10 ? 1 : -1];
typedef char dig_status_stride[sizeof(struct dig_status) == 221 ? 1 : -1];

extern struct dig_status dig_voice_status[32];
void dig_change_voice(int voice, int enable_irq);
#endif

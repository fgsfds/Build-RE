#ifndef PS_AILSS_H
#define PS_AILSS_H

#include "aildefs.h"

struct _SAMPLE {
    DIG_DRIVER *driver;
    unsigned long status;
    void *start[2];
    unsigned long len[2];
    unsigned long pos[2];
    unsigned long done[2];
    long current_buffer;
    long loop_count;
    long loop_start;
    long format;
    unsigned long flags;
    long playback_rate;
    long volume;
    long pan;
    unsigned char pad1[12];
    int playing;
    unsigned char pad2[0x7f0];
    void *SOB;
    void *EOB;
    void *EOS;
    long user_data[8];
    unsigned long system_data[8];
};

struct _DIG_DRIVER {
    void *drvr;                  /* +0x00 */
    unsigned char pad04[8];      /* +0x04 */
    int timer;                   /* +0x0c */
    long half_buffer_size;       /* +0x10 */
    long DMA_rate;               /* +0x14 */
    long hw_format;              /* +0x18 */
    unsigned long pad1c;         /* +0x1c */
    unsigned long DMA_seg;       /* +0x20 */
    unsigned long DMA_sel;       /* +0x24 */
    void *DMA_buf;               /* +0x28 */
    unsigned char pad2c[0x10];   /* +0x2c */
    long channels_per_sample;    /* +0x3c */
    long bytes_per_channel;      /* +0x40 */
    unsigned char pad44[8];      /* +0x44 */
    unsigned long build_size;    /* +0x4c */
    void *build_buffer;          /* +0x50 */
    int playing;                 /* +0x54 */
    int quiet;                   /* +0x58 */
    SAMPLE *samples;             /* +0x5c */
    int n_samples;               /* +0x60 */
    unsigned char pad64[0x24];   /* +0x64..0x87 -> sizeof(DIG_DRIVER) == 0x88 */
};

typedef char SampleLayout[
    sizeof(SAMPLE) == 0x894 && sizeof(DIG_DRIVER) == 0x88 ? 1 : -1
];

#endif

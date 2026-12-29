#ifndef LOT7P_GFVOICE_H
#define LOT7P_GFVOICE_H

/* The stream callback may replace the source block on a refill. */
enum gf1_event { GF1_DONE, GF1_MORE_DATA, GF1_BUFFER_DONE, GF1_PAUSE };
typedef int (*gf1_callback)(int, int, unsigned char **, unsigned long *);

struct dma_buffer;

/* A voice owns fifteen ten-byte buffer descriptions. The packed
   control dword includes a signed channel number in the high word. */
#pragma pack(1)
struct gf1_buffer {
    unsigned long address, length;
    unsigned char flags, reserved;
};

struct gf1_voice {
    unsigned short state;
    unsigned char flags, mode;
    unsigned char *source;
    unsigned short frequency;
    unsigned char reserved0a[2];
    unsigned long source_bytes, played;
    struct dma_buffer *staging;
    unsigned long base, limit;
    unsigned char reserved20[4];
    unsigned long capacity, buffered;
    unsigned short volume, current, next;
    unsigned long cursor, remaining, channel_bytes;
    unsigned char control;
    union {
        long all;
        struct {
            unsigned char ramp, active;
            unsigned short index;
        } parts;
    } partner;
    struct gf1_buffer buffers[15];
    gf1_callback callback;
};
#pragma pack()

typedef char voice_size[(sizeof(struct gf1_buffer) == 10 && sizeof(struct gf1_voice) == 221) ? 1 : -1];
extern struct gf1_voice lot7p_voice_records[32];

extern void lot7p_gf1_set_pan(unsigned short, unsigned short);
extern void lot7p_update_frequency(int, unsigned);
extern void lot7p_apply_volume(struct gf1_voice *, unsigned short, unsigned short);
extern void lot7p_update_voice_control(int, int);
extern void lot7p_write_voice_addresses(int, unsigned long, int, int);

#endif

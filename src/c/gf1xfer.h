#ifndef LOT7P_GF1_XFER_H
#define LOT7P_GF1_XFER_H

extern volatile unsigned long lot7p_voice_busy;
extern volatile unsigned char lot7p_voice_selector_first, lot7p_voice_selector_second;
extern volatile unsigned short lot7p_voice_pending_flags;

#pragma pack(1)
struct voice_transfer {
    unsigned short offset, page;
    unsigned long left, block, done;
};
/* The stop routine accesses only this three-byte suffix. */
struct voice_dma_state {
    unsigned char control;
    unsigned short flags;
};
#pragma pack()
typedef char transfer_layout[sizeof(struct voice_transfer) == 16 ? 1 : -1];
typedef char dma_layout[sizeof(struct voice_dma_state) == 3 ? 1 : -1];
extern volatile struct voice_transfer lot7p_voice_transfer;
extern volatile struct voice_dma_state lot7p_voice_dma_state;

struct dma_buffer {
    unsigned char *source;
    unsigned physical;
};
typedef char dma_buffer_layout[sizeof(struct dma_buffer) == 8 ? 1 : -1];

extern int lot7p_voice_startup_callback(unsigned);
extern void lot7p_start_dram_transfer(unsigned, unsigned, unsigned, unsigned char, unsigned short);

#endif

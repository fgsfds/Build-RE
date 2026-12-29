/* Shared transfer counters used by DMA completion and position queries. */
#ifndef EPB_GF1_DMA_H
#define EPB_GF1_DMA_H

#pragma pack(1)
struct transfer {
    unsigned short offset, page;
    unsigned long left, block, done;
    unsigned char command;
    unsigned short direction;
};
#pragma pack()
typedef char dma_record_size[sizeof(struct transfer) == 19 ? 1 : -1];

extern volatile struct transfer dma_parms;
#endif

#ifndef EPB_GF1_MEM_H
#define EPB_GF1_MEM_H

#pragma pack(1)
/* Each 256 KiB bank keeps its own list. The 15-byte header is on the
 * card and the rest of the first 32 bytes aligns the sample data. */
struct block {
    unsigned long size;
    unsigned long next, prev;
    unsigned short reserved;
    unsigned char flags;
};
#pragma pack()
typedef char gf1_block_size[sizeof(struct block) == 15 ? 1 : -1];

void gf1_read_block(unsigned long address, struct block *block);
#endif

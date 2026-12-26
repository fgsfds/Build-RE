#include "voiceio.h"

#pragma pack(1)
struct voice_dma_channel {
    unsigned char mask;
    unsigned char unmask;
    unsigned char page_port;
    unsigned char reserved[2];
    unsigned short address_port;
    unsigned short count_port;
    unsigned short mask_port;
    unsigned short mode_port;
    unsigned short clear_port;
    unsigned short channel;
};
typedef char voice_dma_stride[sizeof(struct voice_dma_channel) == 17 ? 1 : -1];
#pragma pack()
extern volatile struct voice_dma_channel lot7p_voice_dma[2];

void lot7p_mask_voice_dma(unsigned index);
#pragma aux lot7p_mask_voice_dma parm [eax] modify exact [eax]
void lot7p_mask_voice_dma(unsigned index)
{
    volatile struct voice_dma_channel *p = lot7p_voice_dma + index;
    lot7p_write_port_byte(p->mask_port, p->mask);
}

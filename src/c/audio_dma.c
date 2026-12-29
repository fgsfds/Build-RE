#include "dsp.h"

typedef char dma_model[(sizeof(unsigned) == 4 && sizeof(unsigned short) == 2) ? 1 : -1];

extern unsigned cursor_page(unsigned);
#pragma aux cursor_page = parm [edx] value [edx] modify exact []

extern volatile unsigned lot7p_audio_dma_cursor, lot7p_audio_dma_end;
extern void lot7p_program_audio_dma(int, unsigned);

/* Limit the first transfer to the rest of the current 64 KiB DMA page.
   The interrupt handler continues from the saved cursor and end. The
   final call falls straight through to the second public below. */
void lot7p_begin_audio_dma(unsigned address, unsigned bytes)
{
    unsigned count;
    lot7p_audio_dma_cursor = address;
    lot7p_audio_dma_end = bytes + lot7p_audio_dma_cursor;
    if (cursor_page(lot7p_audio_dma_cursor & 0xffff0000U) == (lot7p_audio_dma_end & 0xffff0000U))
        count = lot7p_audio_dma_end - lot7p_audio_dma_cursor;
    else
        count = 65536U - (lot7p_audio_dma_cursor & 65535U);
    lot7p_program_audio_dma(lot7p_audio_dma_cursor, count);
}

/* On channel 1 the address and count ports each latch low, then high.
   Keep the count bytes for the DSP. Dropping DX after each first write
   makes Watcom reload the port for the second write. */
#define DMA_OUT(port, value) outp((port), dma_args((port), (value)))
extern unsigned pin_count(unsigned);
#pragma aux pin_count = parm [ebx] value [ebx] modify exact []
extern int low_count(int);
#pragma aux low_count = parm [esi] value [esi] modify exact []
extern unsigned dma_args(unsigned, unsigned);
#pragma aux dma_args = parm [edx] [eax] value [eax] modify exact []
extern void release_port(void);
#pragma aux release_port = modify exact [edx]

void lot7p_program_audio_dma(int address, unsigned bytes)
{
    int count, low, high;

    DMA_OUT(10, 5);
    DMA_OUT(12, 0);
    DMA_OUT(11, 0x49);
    DMA_OUT(2, address & 255);
    release_port();
    DMA_OUT(2, (address >> 8) & 255);

    /* Both controllers take the transfer length minus one. */
    count = pin_count(bytes) - 1;
    low = low_count(count & 255);
    DMA_OUT(3, low);
    release_port();
    high = (count >> 8) & 255;
    DMA_OUT(3, high);
    DMA_OUT(0x83, (address >> 16) & 255);
    DMA_OUT(10, 1);

    dsp_write(0x14);
    dsp_write(low);
    dsp_write(high);
}

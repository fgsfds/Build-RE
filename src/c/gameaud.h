/* Game sample playback uses four 32 KiB slots and a double-buffered
   256-byte DMA transfer. The AudioLib mixer has separate state. */
#ifndef LOT7P_GAMEAUD_H
#define LOT7P_GAMEAUD_H

typedef void __far *vector_address;
typedef char game_audio_model[(sizeof(unsigned) == 4 && sizeof(void *) == 4 &&
                               sizeof(unsigned short) == 2 && sizeof(vector_address) == 6) ? 1 : -1];

extern volatile unsigned char lot7p_audio_device;
extern unsigned short lot7p_audio_dos_segment, lot7p_audio_dos_selector;
extern volatile unsigned short lot7p_dsp_base_port, lot7p_saved_pic_mask;
extern vector_address lot7p_saved_audio_vector;
extern unsigned lot7p_audio_dma_base, lot7p_audio_buffer_xor;
extern volatile unsigned lot7p_audio_dma_cursor, lot7p_audio_dma_end;
extern volatile unsigned lot7p_audio_current_buffer;
extern unsigned char *lot7p_sample_cache;
extern volatile int lot7p_channel_positions[4], lot7p_channel_steps[4], lot7p_channel_ends[4];
extern int lot7p_channel_volume_tables[4][256];

extern void lot7p_begin_audio_dma(unsigned, unsigned);
extern void lot7p_program_audio_dma(int, unsigned);
extern void __interrupt lot7p_audio_interrupt(void);

/* Keep EAX for the destination and EDX for the count. Visiting the count
   first lets Watcom push it directly after reserving the loop counter. */
extern void lot7p_mix_audio_samples(unsigned char *, int);
#pragma aux lot7p_mix_audio_samples parm reverse [edx] [eax]

extern void lot7p_disable_interrupts(void);
extern void lot7p_enable_interrupts(void);
extern void lot7p_runtime_set_interrupt_vector(unsigned, vector_address);
#pragma aux lot7p_runtime_set_interrupt_vector parm [eax] [ebx ecx] modify exact [eax ecx]

#endif

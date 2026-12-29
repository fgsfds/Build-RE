#include "gameaud.h"
#include "dsp.h"

extern unsigned next_buffer(unsigned);
#pragma aux next_buffer = parm [eax] value [eax] modify exact []
extern unsigned dsp_device(unsigned);
#pragma aux dsp_device = parm [eax] value [eax] modify exact []

extern void *lot7p_allocate_memory(unsigned);
extern vector_address lot7p_get_interrupt_vector(unsigned long);
#pragma aux lot7p_get_interrupt_vector parm [eax] modify exact [eax edx]

/* DPMI 0100h returns a segment in AX and a selector in DX. The
   selector is retained even when the carry flag signals failure. */
extern unsigned get_dos_segment(unsigned);
#pragma aux get_dos_segment = "mov ax,100h" "int 31h" "jnc ready" "mov ax,0ffffh" \
    "ready:" "mov lot7p_audio_dos_selector,dx" parm [ebx] value [eax] modify exact [eax edx ebx]

extern void fill_cache(void *, unsigned, unsigned long);
#pragma aux fill_cache = "rep stosd" parm [edi] [ecx] [eax] modify exact [edi ecx]

/* The four reads delay reset. A missing AAh response leaves AX set to
   one, which the speaker command overwrites without testing it. */
extern void reset_dsp(void);
#pragma aux reset_dsp = "mov al,1" "mov dx,lot7p_dsp_base_port" "add dx,6" \
    "out dx,al" "in al,dx" "in al,dx" "in al,dx" "in al,dx" "xor al,al" "out dx,al" \
    "add dx,4" "mov cx,100" "poll:" "in al,dx" "cmp al,0aah" "je ready" "loop poll" \
    "mov ax,1" "jmp done" "ready:" "xor ax,ax" "done:" modify exact [eax ecx edx]

/* Save AX before clearing AH. Only the low byte goes back to the PIC. */
extern unsigned pic_enable(unsigned);
#pragma aux pic_enable = "in al,dx" "mov lot7p_saved_pic_mask,ax" "xor ah,ah" "and al,7fh" \
    parm [edx] value [eax] modify exact [eax edx]

int lot7p_initialize_audio(void)
{
    unsigned char *cache;
    int i;

    if (lot7p_audio_device) {
        if (lot7p_audio_dos_segment == 0xffff) {
            lot7p_audio_dos_segment = get_dos_segment(32);
            if (lot7p_audio_dos_segment == 0xffff)
                return -1;
            lot7p_audio_dma_base = (lot7p_audio_dos_segment & 0xffffU) << 4;
        }

        cache = lot7p_allocate_memory(131072);
        lot7p_sample_cache = cache;
        if (cache == 0)
            return -1;
        fill_cache(cache, 32768, 0x80808080);

        lot7p_dsp_base_port = 0x220 + (dsp_device(lot7p_audio_device) - 1) * 16;
        reset_dsp();
        dsp_write(0xd1);
        dsp_write(0x40);
        dsp_write(0xa6);

        outp(0x21, pic_enable(0x21) & 65535U);
        lot7p_saved_audio_vector = lot7p_get_interrupt_vector(15);
        lot7p_disable_interrupts();
        lot7p_runtime_set_interrupt_vector(15, (vector_address)lot7p_audio_interrupt);
        lot7p_enable_interrupts();

        for (i = 0; i < 4; i++) {
            lot7p_channel_positions[i] = -1;
            lot7p_channel_steps[i] = 0;
            lot7p_channel_ends[i] = 0;
        }

        /* XOR switches halves even when the base is not 512-byte aligned. */
        lot7p_audio_current_buffer = lot7p_audio_dma_base;
        lot7p_audio_buffer_xor = next_buffer(lot7p_audio_current_buffer + 256) ^ lot7p_audio_current_buffer;
        lot7p_mix_audio_samples((unsigned char *)lot7p_audio_current_buffer, 256);
        lot7p_begin_audio_dma(lot7p_audio_current_buffer, 256);
        lot7p_audio_current_buffer ^= lot7p_audio_buffer_xor;
        lot7p_mix_audio_samples((unsigned char *)lot7p_audio_current_buffer, 256);
    }
    return 0;
}

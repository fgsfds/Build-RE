#include "dsp.h"

typedef void __far *vector_address;
typedef char irq_model[(sizeof(vector_address) == 6 && sizeof(unsigned short) == 2) ? 1 : -1];

extern unsigned pic_port(unsigned);
#pragma aux pic_port = parm [edx] value [edx] modify exact []
extern unsigned pic_value(unsigned);
#pragma aux pic_value = parm [eax] value [eax] modify exact []
extern unsigned short saved_mask(unsigned short);
#pragma aux saved_mask = parm [bx] value [bx] modify exact []
extern unsigned short segment_word(unsigned short);
#pragma aux segment_word = parm [dx] value [dx] modify exact []

extern volatile unsigned char lot7p_audio_device;
extern volatile unsigned short lot7p_audio_dos_segment, lot7p_audio_dos_selector;
extern vector_address lot7p_saved_audio_vector;
extern volatile unsigned short lot7p_saved_pic_mask;

/* DPMI 0101h frees by selector. The segment is the allocation sentinel. */
extern void release_dos(void);
#pragma aux release_dos = "mov ax,101h" "mov dx,lot7p_audio_dos_selector" "int 31h" modify exact [eax edx]

extern void lot7p_disable_interrupts(void);
extern void lot7p_enable_interrupts(void);
extern void lot7p_runtime_set_interrupt_vector(unsigned, vector_address);
#pragma aux lot7p_runtime_set_interrupt_vector parm [eax] [ebx ecx] modify exact [eax ecx]

/* Turn off the speaker before releasing the transfer buffer. Only the
   vector restore runs with interrupts disabled. Leave the cache alone. */
void lot7p_shutdown_audio(void)
{
    unsigned short mask;
    unsigned port;

    if (lot7p_audio_device) {
        dsp_write(0xd3);
        if (segment_word(lot7p_audio_dos_segment) != 0xffffU) {
            release_dos();
            lot7p_audio_dos_segment = 0xffffU;
        }
        mask = saved_mask(lot7p_saved_pic_mask);
        port = pic_port(0x21);
        outp(port, pic_value(mask));
        lot7p_disable_interrupts();
        lot7p_runtime_set_interrupt_vector(15, lot7p_saved_audio_vector);
        lot7p_enable_interrupts();
    }
}

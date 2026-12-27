#include "vectors.h"

extern void lot7p_serial_handler(void);
extern long lot7p_prepare_serial_buffers(void);
#pragma aux lot7p_prepare_serial_buffers modify exact [eax]

/* MOV EDX,CS. The segment extraction keeps the handler offset in EAX
   and uses only DX for DS in the DOS register block. */
extern unsigned code_selector(void);
#pragma aux code_selector = 0x8c 0xca value [edx] modify exact [edx]

extern unsigned short pointer_segment(unsigned, unsigned);
#pragma aux pointer_segment = parm [edx] [eax] value [dx] modify exact []

void lot7p_install_serial_vectors(void)
{
    union registers r;
    struct lot7p_segments sr;
    long buffer;

    /* Save the DOS vector and the real mode vector reported by DPMI. */
    r.x.eax = 0x3500U + lot7p_serial_irq;
    sr.es = 0;
    sr.ds = 0;
    lot7p_dos_interrupt_segments(0x21, &r, &r, &sr);
    lot7p_dos_segment = sr.es;
    lot7p_dos_offset = r.x.ebx;
    r.x.eax = 0x200;
    *(unsigned char *)&r.x.ebx = lot7p_serial_irq;
    lot7p_dos_interrupt(0x31, &r, &r);
    lot7p_dpmi_segment = (unsigned short)r.x.ecx;
    lot7p_dpmi_offset = (unsigned short)r.x.edx;

    /* The real mode handler starts 21 bytes into the DOS buffer. */
    buffer = lot7p_prepare_serial_buffers();
    r.x.eax = 0x2500U + lot7p_serial_irq;
    r.x.edx = (unsigned)lot7p_serial_handler;
    sr.ds = pointer_segment(code_selector(), (unsigned)lot7p_serial_handler);
    sr.es = 0;
    lot7p_dos_interrupt_segments(0x21, &r, &r, &sr);
    r.x.eax = 0x201;
    *(unsigned char *)&r.x.ebx = lot7p_serial_irq;
    r.x.ecx = (buffer >> 4) & 0xffff;
    r.x.edx = 0x15;
    lot7p_dos_interrupt(0x31, &r, &r);
}

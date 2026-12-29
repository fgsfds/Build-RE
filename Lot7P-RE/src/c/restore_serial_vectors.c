#include "vectors.h"

void lot7p_restore_serial_vectors(void)
{
    union registers r;
    struct lot7p_segments sr;

    r.x.eax = 0x2500U + lot7p_serial_irq;
    r.x.edx = lot7p_dos_offset;
    sr.ds = lot7p_dos_segment;
    sr.es = 0;
    lot7p_dos_interrupt_segments(0x21, &r, &r, &sr);

    r.x.eax = 0x201;
    *(unsigned char *)&r.x.ebx = lot7p_serial_irq;
    r.x.ecx = lot7p_dpmi_segment;
    r.x.edx = lot7p_dpmi_offset;
    lot7p_dos_interrupt(0x31, &r, &r);
}

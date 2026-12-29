#include "spacewar.h"
#include "dosregs.h"

extern int lot7p_dos_interrupt(int, union registers *, union registers *);
extern const char lot7p_real_memory_error[];
extern int lot7p_print_formatted(const char *, ...);
#pragma aux lot7p_print_formatted parm caller [] modify exact [eax]

int lot7p_allocate_driver_buffer(void)
{
    union registers r;
    int paragraphs = 16;

    r.w.ax = 0x100;
    r.w.bx = paragraphs;
    lot7p_dos_interrupt(0x31, &r, &r);
    lot7p_driver_buffer_segment = r.x.eax;
    if (r.x.carry) {
        lot7p_print_formatted(lot7p_real_memory_error);
        return 0;
    }
    return 1;
}

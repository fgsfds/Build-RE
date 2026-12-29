#include "dpmireg.h"

int intdos(union registers *, union registers *);
#pragma aux intdos modify exact [eax edx]

static unsigned long clock_start;

static unsigned long clock_value(void)
{
    union registers regs;

    /* DOS get time returns CH:CL:DH and hundredths in DL. */
    regs.h.ah = 0x2c;
    intdos(&regs, &regs);
    return ((regs.h.ch * 60UL + regs.h.cl) * 60UL + regs.h.dh) * 100UL + regs.h.dl;
}

void __clock_init(void)
{
    clock_start = clock_value();
}

unsigned long __clock(void)
{
    unsigned long now = clock_value();
    /* Account for a midnight rollover. */
    if (now < clock_start)
        now += 8640000UL;
    return now - clock_start;
}

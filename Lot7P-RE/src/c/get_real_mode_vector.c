#include "spacewar.h"
#include "dosregs.h"

extern int lot7p_dos_interrupt(int, union registers *, union registers *);

unsigned char __far *lot7p_get_real_mode_vector(int number)
{
    union registers r;
    unsigned char __far *address;

    r.x.eax = 0x200;
    r.h.bl = number;
    lot7p_dos_interrupt(0x31, &r, &r);
    address = (unsigned char *)(((unsigned)r.w.cx << 4) + (unsigned short)r.x.edx);
    return address;
}

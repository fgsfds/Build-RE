// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "vectors.h"

/* Packed DPMI 0300h register image. The BIOS writes its result into
   this block, distinct from the protected-mode registers on the stack. */
#pragma pack(1)
struct real_regs {
    unsigned edi, esi, ebp, reserved, ebx, edx, ecx, eax;
    unsigned short flags, es, ds, fs, gs, ip, cs, sp, ss;
};
#pragma pack()
typedef char real_mode_size[sizeof(struct real_regs) == 50 ? 1 : -1];
extern struct real_regs lot7p_real_mode_registers;
extern unsigned char lot7p_vesa_bank_shift;

extern void *lot7p_fill_bytes(void *, int, unsigned);
#pragma aux lot7p_fill_bytes modify exact [eax edx ebx]

/* Both results go to the serial installer's shared exit, which drops
   the 40 local bytes and returns EAX after restoring five registers. */
extern int lot7p_return_vesa(int);
#pragma aux lot7p_return_vesa aborts parm [eax] modify exact []

/* Read DS into EDX (8C DA). The register-only segment extraction
   consumes EAX. Keep the address of the window word in EAX, too. */
extern short *granularity(short *);
#pragma aux granularity = parm [eax] value [eax] modify exact []
extern unsigned data_selector(void);
#pragma aux data_selector = 0x8c 0xda value [edx] modify exact [edx]
extern unsigned short pointer_segment(unsigned, unsigned);
#pragma aux pointer_segment = parm [edx] [eax] value [dx] modify exact [eax]
extern unsigned set_mode(int);
#pragma aux set_mode = "mov ax,4f02h" "int 10h" parm [ebx] value [eax] modify exact [eax ebx ecx edx]

#define REAL lot7p_real_mode_registers

int lot7p_set_vesa_mode(short mode)
{
    union registers r;
    struct lot7p_segments sr;
    short segment, banks;
    short *info;

    /* Allocate sixteen paragraphs for the VBE mode information. */
    lot7p_fill_bytes(&sr, 0, sizeof(sr));
    r.w.ax = 0x100;
    r.w.bx = 16;
    lot7p_dos_interrupt_segments(0x31, &r, &r, &sr);
    segment = r.x.eax;

    lot7p_fill_bytes(&REAL, 0, sizeof(REAL));
    REAL.eax = 0x4f01;
    REAL.ecx = mode;
    REAL.es = segment;
    REAL.edi = 0;
    r.w.ax = 0x300;
    r.h.bl = 0x10;
    r.h.bh = 0;
    r.w.cx = 0;
    sr.es = pointer_segment(data_selector(), (unsigned)&REAL);
    r.x.edi = (unsigned)&REAL;
    lot7p_dos_interrupt_segments(0x31, &r, &r, &sr);
    if ((REAL.eax & 0xffff) != 0x4f)
        return lot7p_return_vesa(-1);

    /* WinGranularity is the word at byte 4, in KiB. Convert a
       64 KiB page number into the bank units used by function 4F05h. */
    info = (short *)((unsigned)segment << 4);
    banks = 64 / *granularity(info + 2);
    lot7p_vesa_bank_shift = 0;
    while (banks > 1) {
        banks >>= 1;
        ++lot7p_vesa_bank_shift;
    }
    if ((set_mode(mode) & 0xffff) != 0x4f)
        return lot7p_return_vesa(-1);
    return lot7p_return_vesa(0);
}

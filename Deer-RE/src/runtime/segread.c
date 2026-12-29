/* Adapted from Fate-RE for CLIB3R. See README.md. */
#define RDH_SEGMENTS_ONLY
#include "dpmireg.h"

/* MOV EAX,selector uses 8C with the selector in bits 3..5 of ModR/M.
 * Watcom 10.5 accepts AX and emits an unwanted operand-size prefix. */
extern unsigned short read_cs(void);
#pragma aux read_cs = 0x8c 0xc8 value [ax] modify exact [eax];
extern unsigned short read_ds(void);
#pragma aux read_ds = 0x8c 0xd8 value [ax] modify exact [eax];
extern unsigned short read_es(void);
#pragma aux read_es = 0x8c 0xc0 value [ax] modify exact [eax];
extern unsigned short read_ss(void);
#pragma aux read_ss = 0x8c 0xd0 value [ax] modify exact [eax];
extern unsigned short read_fs(void);
#pragma aux read_fs = 0x8c 0xe0 value [ax] modify exact [eax];
extern unsigned short read_gs(void);
#pragma aux read_gs = 0x8c 0xe8 value [ax] modify exact [eax];

void segread(struct segments *out)
{
    out->cs = read_cs();
    out->ds = read_ds();
    out->es = read_es();
    out->ss = read_ss();
    out->fs = read_fs();
    out->gs = read_gs();
}

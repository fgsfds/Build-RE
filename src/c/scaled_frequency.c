/* Adapted from Deer-RE GF1NOTE. See LICENSES/README.md. */
#include "gf1note.h"

/* Keep the fraction and the two products in the original registers.
   These constraints emit no instructions. */
extern unsigned in_ebx(unsigned);
#pragma aux in_ebx = parm nomemory [ebx] value [ebx] modify exact []
extern unsigned in_ecx(unsigned);
#pragma aux in_ecx = parm nomemory [ecx] value [ecx] modify exact []

long lot7p_scaled_frequency(struct wave_struct *wave, int note)
{
    long low, high;
    int fraction;

    note -= wave->scale_frequency;
    note = (unsigned)note * wave->scale_factor;
    fraction = note & 1023;
    note = (note >> 10) + wave->scale_frequency;
    if (note < 0)
        note = 0;
    if (note >= 128)
        return lot7p_gf1_scale_table[127];
    low = lot7p_gf1_scale_table[note];
    high = lot7p_gf1_scale_table[note + 1];
    if (note >= 95) {
        fraction = in_ecx(fraction);
        low >>= 5;
        low = (unsigned long)low + ((long)in_ebx(((unsigned long)high - low) * fraction) >> 10);
        return (unsigned long)low << 5;
    }
    return (unsigned long)low + ((long)in_ecx(((unsigned long)high - low) * fraction) >> 10);
}

/* Supply the alignment before the next procedure. */
void lot7p_scaled_frequency_end(void) {}
